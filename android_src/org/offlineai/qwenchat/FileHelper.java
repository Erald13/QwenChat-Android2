package org.offlineai.qwenchat;

import android.content.Context;
import android.content.Intent;
import android.database.Cursor;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Matrix;
import android.graphics.pdf.PdfRenderer;
import android.media.ExifInterface;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;

import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.TextRecognizer;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

/** File work for attachments.py. All but pickerIntent() must run off the UI thread. */
public class FileHelper {
    public static Intent pickerIntent() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("*/*");  // .md has no reliable MIME type, so the app checks the type itself
        intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
        return intent;
    }

    public static String displayName(Context context, Uri uri) {
        try (Cursor c = context.getContentResolver().query(
                uri, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) {
            if (c != null && c.moveToFirst() && c.getString(0) != null) return c.getString(0);
        }
        return uri.getLastPathSegment();
    }

    /** Copies the picked file into the app's cache. False if it is larger than maxBytes. */
    public static boolean copy(Context context, Uri uri, String path, long maxBytes) throws IOException {
        try (InputStream in = context.getContentResolver().openInputStream(uri);
             OutputStream out = new FileOutputStream(path)) {
            byte[] buffer = new byte[65536];
            long total = 0;
            for (int n; (n = in.read(buffer)) > 0; ) {
                total += n;
                if (total > maxBytes) return false;
                out.write(buffer, 0, n);
            }
        }
        return true;
    }

    /** Writes an upright JPEG of at most about 2000 px (for the preview and for OCR). */
    public static void prepareImage(String source, String target) throws IOException {
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inJustDecodeBounds = true;
        BitmapFactory.decodeFile(source, o);
        o.inSampleSize = 1;
        while (Math.max(o.outWidth, o.outHeight) / o.inSampleSize > 2000) o.inSampleSize *= 2;
        o.inJustDecodeBounds = false;
        Bitmap bitmap = BitmapFactory.decodeFile(source, o);
        if (bitmap == null) throw new IOException("Not a readable image");
        int exif = new ExifInterface(source).getAttributeInt(ExifInterface.TAG_ORIENTATION, 1);
        int degrees = exif == 6 ? 90 : exif == 3 ? 180 : exif == 8 ? 270 : 0;
        if (degrees != 0) {
            Matrix m = new Matrix();
            m.postRotate(degrees);
            bitmap = Bitmap.createBitmap(bitmap, 0, 0, bitmap.getWidth(), bitmap.getHeight(), m, true);
        }
        // JPEG has no transparency: put transparent PNGs on white, not black
        Bitmap flat = Bitmap.createBitmap(bitmap.getWidth(), bitmap.getHeight(), Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(flat);
        canvas.drawColor(Color.WHITE);
        canvas.drawBitmap(bitmap, 0, 0, null);
        try (OutputStream out = new FileOutputStream(target)) {
            flat.compress(Bitmap.CompressFormat.JPEG, 90, out);
        }
    }

    private static String read(TextRecognizer recognizer, Bitmap bitmap) throws Exception {
        return Tasks.await(recognizer.process(InputImage.fromBitmap(bitmap, 0))).getText();
    }

    public static String ocrImage(String path) throws Exception {
        TextRecognizer recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
        try {
            return read(recognizer, BitmapFactory.decodeFile(path));
        } finally {
            recognizer.close();
        }
    }

    /** OCR for scanned PDFs: renders the first pages and reads them. */
    public static String ocrPdf(String path, int maxPages) throws Exception {
        TextRecognizer recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
        StringBuilder text = new StringBuilder();
        try (ParcelFileDescriptor fd = ParcelFileDescriptor.open(new File(path), ParcelFileDescriptor.MODE_READ_ONLY);
             PdfRenderer pdf = new PdfRenderer(fd)) {
            for (int i = 0; i < Math.min(maxPages, pdf.getPageCount()); i++) {
                try (PdfRenderer.Page page = pdf.openPage(i)) {
                    float scale = 1600f / Math.max(page.getWidth(), page.getHeight());
                    Bitmap bitmap = Bitmap.createBitmap(Math.max(1, (int) (page.getWidth() * scale)),
                            Math.max(1, (int) (page.getHeight() * scale)), Bitmap.Config.ARGB_8888);
                    bitmap.eraseColor(Color.WHITE);
                    page.render(bitmap, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY);
                    text.append(read(recognizer, bitmap)).append('\n');
                    bitmap.recycle();
                }
            }
        } finally {
            recognizer.close();
        }
        return text.toString();
    }
}
