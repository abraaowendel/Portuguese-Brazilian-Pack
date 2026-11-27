import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.text.MessageFormat;
import java.util.*;
import java.util.jar.*;

/** Independent Java reader / MessageFormat check. Does not launch or change the IDE. */
public class ResourceCheck {
  static String decode(String encoded) {
    return new String(Base64.getDecoder().decode(encoded), StandardCharsets.UTF_8);
  }
  public static void main(String[] args) throws Exception {
    int entries = 0, patterns = 0, unsupported = 0;
    Map<String, Properties> bundles = new HashMap<>();
    try (JarFile jar = new JarFile(args[0])) {
      for (String line : Files.readAllLines(Path.of(args[1]), StandardCharsets.UTF_8)) {
        String[] parts = line.split("\t", -1);
        String path = decode(parts[0]), key = decode(parts[1]);
        String target = decode(parts[2]), source = decode(parts[3]);
        if (!bundles.containsKey(path)) {
          Properties properties = new Properties();
          try (InputStream input = jar.getInputStream(jar.getJarEntry(path))) {
            properties.load(new InputStreamReader(input, StandardCharsets.UTF_8));
          }
          bundles.put(path, properties);
        }
        if (!target.equals(bundles.get(path).getProperty(key))) {
          throw new AssertionError("Java properties mismatch: " + path + ":" + key);
        }
        if (source.matches("(?s).*\\{\\d+.*")) {
          try { new MessageFormat(source, Locale.US); }
          catch (IllegalArgumentException e) { unsupported++; entries++; continue; }
          new MessageFormat(target, Locale.forLanguageTag("pt-BR"));
          patterns++;
        }
        entries++;
      }
    }
    System.out.printf("PASS: Java read %,d entries in %,d bundles; %,d MessageFormat patterns; %,d unsupported original patterns (ICU/manual review).%n",
        entries, bundles.size(), patterns, unsupported);
  }
}
