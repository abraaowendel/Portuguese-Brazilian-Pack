import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from l10n import apply_batch, digest, escape, extract, load, message_format, originals, properties, save, validate, write_properties, zip_bytes


class PropertiesTest(unittest.TestCase):
    def test_java_syntax(self):
        values, duplicates = properties('  ! comment\\\nkey : value\na\\=b=one\\\n   two\nspace\\ key hello\nu=\\u00e7\\nnext\n')
        self.assertEqual(values, {'key':'value','a=b':'onetwo','space key':'hello','u':'ç\nnext'})
        self.assertFalse(duplicates)

    def test_escaped_unicode_literal(self):
        self.assertEqual(properties(r'key=\\uZZZZ')[0]['key'], r'\uZZZZ')
        with self.assertRaises(ValueError): properties(r'key=\uZZZZ')

    def test_surrogate_pair(self):
        self.assertEqual(properties(r'emoji=\uD83D\uDE00')[0]['emoji'], '😀')

    def test_duplicates_after_unescaping(self):
        values, dup = properties('a=1\n\\u0061=2')
        self.assertEqual(dup, ['a']); self.assertEqual(values['a'], '2')

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'bundle.properties'
            expected = {'a=b': ' ação\n😀\\end', 'spaced key': '#!: x', 'c': '{0}'}
            write_properties(path, expected)
            self.assertEqual(properties(path.read_text())[0], expected)

    def test_unterminated(self):
        with self.assertRaises(ValueError): properties('key=broken\\')


class IntegrityTest(unittest.TestCase):
    def test_jar_extraction_ignores_other_language_packs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            save(root/'product-info.json', {'buildNumber':'263.test'})
            (root/'lib').mkdir()
            (root/'lib/test.jar').write_bytes(zip_bytes({'messages/Test.properties':b'key=Open', 'messages/Test_ja.properties':b'key=Other'}))
            pack = root/'plugins/localization-ja/lib'; pack.mkdir(parents=True)
            (pack/'ja.jar').write_bytes(zip_bytes({'messages/Test.properties':b'key=Other'}))
            output = root/'catalog.json';extract(root, output)
            source, conflicts = originals(load(output))
            self.assertEqual(source, {'messages/Test.properties':{'key':'Open'}})
            self.assertFalse(conflicts)

    def test_full_sentence_preserves_parameters_and_markup(self):
        self.assertEqual(validate('<html>File {0} costs %s &amp; {1,number}</html>', '<html>O arquivo {0} custa %s &amp; {1,number}</html>'), [])

    def test_repeated_parameter_loss(self):
        self.assertIn('tokens', validate('{0} references {0}', '{0} referencia'))

    def test_html_attribute_loss(self):
        self.assertIn('tokens', validate('<a href="{0}">Open</a>', '<a>Abrir</a>'))

    def test_inspection_and_code_markers(self):
        self.assertIn('tokens', validate('Unused #ref #loc', 'Sem uso #loc'))
        self.assertIn('tokens', validate('Run `git status`', 'Execute `git checkout`'))

    def test_code_fragments_remain_exact(self):
        self.assertIn('code-fragment', validate('Call <code>Thread.#ref()</code>', 'Chamar <code>thread.#ref()</code>'))
        self.assertFalse(validate('Call <code>Thread.#ref()</code>', 'Chamar <code>Thread.#ref()</code>'))

    def test_method_names_are_case_sensitive(self):
        self.assertIn('method-name', validate("Generate 'hashCode()'", "Gerar 'hashcode()'"))
        self.assertFalse(validate("Generate 'hashCode()'", "Gerar 'hashCode()'"))

    def test_windows_environment_variable_is_not_printf(self):
        self.assertFalse(validate('Add to %Path% variable and run %s', 'Adicione à variável %Path% e execute %s'))
        self.assertIn('tokens', validate('Use %Path% variable', 'Use a variável %PATH%'))
        self.assertIn('tokens', validate('Use %s and %Path%', 'Use %d e %Path%'))

    def test_percentages_after_parameters_are_not_printf(self):
        self.assertFalse(validate('From {0}% to {1}% of file', 'De {0}% a {1}% do arquivo'))
        self.assertIn('tokens', validate('From {0}% to {1}% of file', 'De {0} a {1}% do arquivo'))
        self.assertIn('tokens', validate('{0}%s', '{0}%d'))

    def test_unicode_line_separator_is_part_of_value(self):
        self.assertEqual(properties('key=one\u2028two')[0], {'key':'one\u2028two'})

    def test_choice_selectors_and_format_styles(self):
        source = '{0,choice,0#No files|1#One file|2#{0} files}'
        target = '{0,choice,0#Nenhum arquivo|1#Um arquivo|2#{0} arquivos}'
        self.assertFalse(validate(source, target))
        self.assertIn('message-format', validate(source, target.replace('2#', '3#')))
        self.assertIn('message-format', validate('{0,number,integer} files', '{0,number,currency} arquivos'))

    def test_quoted_parameters_are_not_active(self):
        self.assertEqual(message_format("'{0}' and {1}"), message_format("'{0}' e {1}"))
        self.assertIn('message-format', validate("'{0}' and {1}", "''{0}'' e {1}"))

    def test_mnemonics(self):
        self.assertIn('mnemonic-&', validate('&Open', 'Abrir'))
        self.assertFalse(validate('Op_en', 'A_brir'))

    def test_no_english_padding(self):
        self.assertIn('unchanged', validate('Java', 'Java'))
        self.assertIn('empty', validate('Open', ''))

    def test_path_collisions(self):
        catalog = {'bundles': {'messages/Test.properties': {'variants': [
            {'values': {'same':'a', 'different':'b'}}, {'values': {'same':'a', 'different':'c'}}]}}}
        source, conflicts = originals(catalog)
        self.assertEqual(source['messages/Test.properties'], {'same':'a'})
        self.assertEqual(conflicts, [['messages/Test.properties','different']])

    def test_zip_reproducibility(self):
        one = zip_bytes({'b': b'two', 'a': b'one'})
        self.assertEqual(one, zip_bytes({'a': b'one', 'b': b'two'}))
        with zipfile.ZipFile(io.BytesIO(one)) as archive: self.assertIsNone(archive.testzip())

    def test_incremental_batch_rejects_stale_and_unsafe(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp); catalog = folder/'catalog.json'; batch = folder/'batch.json'; resources = folder/'resources'
            save(catalog, {'bundles': {'messages/Test.properties': {'variants': [{'values': {'key':'Open'}}]}}})
            row = {'path':'messages/Test.properties','key':'key','source_sha256':digest(b'Old'), 'translation':'Abrir','review':'linguistic-reviewed'}
            save(batch,[row])
            with self.assertRaisesRegex(ValueError,'Stale'): apply_batch(catalog,resources,batch)
            row['source_sha256']=digest(b'Open'); row['path']='../outside.properties';save(batch,[row])
            with self.assertRaisesRegex(ValueError,'Unsafe'): apply_batch(catalog,resources,batch)
            row['path']='messages/Test.properties';save(batch,[row]);apply_batch(catalog,resources,batch)
            self.assertEqual(properties((resources/row['path']).read_text())[0], {'key':'Abrir'})


if __name__ == '__main__': unittest.main()
