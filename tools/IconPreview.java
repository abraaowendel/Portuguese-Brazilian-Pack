import com.github.weisj.jsvg.parser.SVGLoader;
import com.github.weisj.jsvg.view.ViewBox;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;

/** Render the native vector using the same JSVG library bundled with the target IDE. */
public class IconPreview {
  public static void main(String[] args) throws Exception {
    Path output = Path.of(args[1]);
    Files.createDirectories(output);
    for (String variant : new String[]{"pluginIcon", "pluginIcon_dark"}) {
      var document = new SVGLoader().load(Path.of(args[0], variant + ".svg").toUri().toURL());
      if (document == null) throw new AssertionError("Invalid SVG: " + variant);
      for (int size : new int[]{40, 80, 512}) {
        var image = new BufferedImage(size, size, BufferedImage.TYPE_INT_ARGB);
        var graphics = image.createGraphics();
        graphics.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        document.render((Component)null, graphics, new ViewBox(size, size));
        graphics.dispose();
        if ((image.getRGB(0,0) >>> 24) != 0) throw new AssertionError("Expected transparent padding");
        ImageIO.write(image, "png", output.resolve(variant + "-" + size + ".png").toFile());
      }
    }
    System.out.println("PASS: light/dark SVGs rendered at 40, 80 and 512 px; transparent padding verified");
  }
}
