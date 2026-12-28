import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.Locale;
import javax.imageio.ImageIO;

/** Reject blank or obscured emulator screenshots using only the CI JDK. */
class CheckAndroidFrame {
    public static void main(String[] args) throws IOException {
        if (args.length != 1) {
            throw new IllegalArgumentException("Expected one screenshot path");
        }
        BufferedImage image = ImageIO.read(new File(args[0]));
        if (image == null) {
            throw new IOException("Unreadable screenshot: " + args[0]);
        }

        long felt = 0;
        long cards = 0;
        for (int y = 0; y < image.getHeight(); y++) {
            for (int x = 0; x < image.getWidth(); x++) {
                int rgb = image.getRGB(x, y);
                int red = (rgb >> 16) & 255;
                int green = (rgb >> 8) & 255;
                int blue = rgb & 255;
                if (green > red + 4 && green > blue + 2 && green < 100) {
                    felt++;
                }
                if (red > 180 && green > 175 && blue > 150) {
                    cards++;
                }
            }
        }

        double pixels = (double) image.getWidth() * image.getHeight();
        System.out.printf(Locale.ROOT, "%s: felt=%.1f%%, cards=%.1f%%%n",
                args[0], 100 * felt / pixels, 100 * cards / pixels);
        if (felt / pixels < 0.40 || cards / pixels < 0.03) {
            System.err.println("Expected the card table and visible cards. Screenshot is blank or obscured.");
            System.exit(1);
        }
    }
}
