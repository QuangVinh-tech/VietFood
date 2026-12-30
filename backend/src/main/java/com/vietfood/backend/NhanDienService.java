package com.vietfood.backend;

import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtException;
import ai.onnxruntime.OrtSession;
import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.FloatBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.IntStream;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.json.JsonParserFactory;
import org.springframework.stereotype.Service;

@Service
public class NhanDienService {

    public record MonAn(String mon, double doTinCay) {}

    public record KetQua(boolean nhanDien, double nguong, List<MonAn> ketQua) {}

    private static final int KICH_THUOC = 224;

    private final OrtEnvironment moiTruong = OrtEnvironment.getEnvironment();
    private final OrtSession phien;
    private final List<String> lop;
    private final double[] mean;
    private final double[] std;
    private final double nguong;

    public NhanDienService(@Value("${vietfood.model-dir}") String thuMuc) throws IOException, OrtException {
        Path goc = Path.of(thuMuc);
        Map<String, Object> cauHinh = JsonParserFactory.getJsonParser()
                .parseMap(Files.readString(goc.resolve("ket_qua.json")));
        lop = ((List<?>) cauHinh.get("lop")).stream().map(Object::toString).toList();
        mean = mangSo(cauHinh.get("mean"));
        std = mangSo(cauHinh.get("std"));
        nguong = ((Number) cauHinh.get("nguong_tin_cay")).doubleValue();
        phien = moiTruong.createSession(goc.resolve("mo_hinh.onnx").toString(), new OrtSession.SessionOptions());
    }

    public KetQua nhanDien(BufferedImage anh) throws OrtException {
        float[] duLieu = tienXuLy(anh);
        long[] hinhDang = {1, 3, KICH_THUOC, KICH_THUOC};
        try (OnnxTensor vao = OnnxTensor.createTensor(moiTruong, FloatBuffer.wrap(duLieu), hinhDang);
             OrtSession.Result ra = phien.run(Map.of("anh", vao), Set.of("logits"))) {
            double[] xacSuat = softmax(((float[][]) ra.get(0).getValue())[0]);
            List<MonAn> top3 = IntStream.range(0, xacSuat.length).boxed()
                    .sorted(Comparator.comparingDouble((Integer i) -> xacSuat[i]).reversed())
                    .limit(3)
                    .map(i -> new MonAn(lop.get(i), Math.round(xacSuat[i] * 10000) / 10000.0))
                    .toList();
            boolean datNguong = top3.get(0).doTinCay() >= nguong;
            return new KetQua(datNguong, nguong, datNguong ? top3 : new ArrayList<>());
        }
    }

    /** Giống lúc huấn luyện: đổi về 224x224, chia 255, chuẩn hóa theo mean/std, thứ tự kênh R, G, B. */
    private float[] tienXuLy(BufferedImage anh) {
        // Thu nhỏ dần từng nửa để gần với cách thu nhỏ của PIL khi huấn luyện
        int w = anh.getWidth();
        int h = anh.getHeight();
        BufferedImage hienTai = veLai(anh, w, h);
        while (w / 2 >= KICH_THUOC || h / 2 >= KICH_THUOC) {
            w = Math.max(KICH_THUOC, w / 2);
            h = Math.max(KICH_THUOC, h / 2);
            hienTai = veLai(hienTai, w, h);
        }
        hienTai = veLai(hienTai, KICH_THUOC, KICH_THUOC);

        int dienTich = KICH_THUOC * KICH_THUOC;
        float[] kq = new float[3 * dienTich];
        for (int y = 0; y < KICH_THUOC; y++) {
            for (int x = 0; x < KICH_THUOC; x++) {
                int rgb = hienTai.getRGB(x, y);
                int[] kenh = {(rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255};
                for (int c = 0; c < 3; c++) {
                    kq[c * dienTich + y * KICH_THUOC + x] = (float) ((kenh[c] / 255.0 - mean[c]) / std[c]);
                }
            }
        }
        return kq;
    }

    private static BufferedImage veLai(BufferedImage nguon, int w, int h) {
        BufferedImage dich = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = dich.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR);
        g.drawImage(nguon, 0, 0, w, h, Color.WHITE, null);
        g.dispose();
        return dich;
    }

    private static double[] softmax(float[] logits) {
        double lonNhat = Double.NEGATIVE_INFINITY;
        for (float v : logits) {
            lonNhat = Math.max(lonNhat, v);
        }
        double[] kq = new double[logits.length];
        double tong = 0;
        for (int i = 0; i < logits.length; i++) {
            kq[i] = Math.exp(logits[i] - lonNhat);
            tong += kq[i];
        }
        for (int i = 0; i < kq.length; i++) {
            kq[i] /= tong;
        }
        return kq;
    }

    private static double[] mangSo(Object danhSach) {
        return ((List<?>) danhSach).stream().mapToDouble(v -> ((Number) v).doubleValue()).toArray();
    }
}
