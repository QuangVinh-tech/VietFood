package com.vietfood.backend;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
public class MonAnController {

    public record MonAn(String ma, String ten, String nhom, Double khoiLuongChuan,
                        Double nangLuong, Double protein, Double chatBeo, Double carb, String nguon) {
        boolean coDuLieu() {
            return khoiLuongChuan != null && nangLuong != null && protein != null
                    && chatBeo != null && carb != null;
        }
    }

    public record DinhDuong(String ma, String ten, boolean coDuLieu, Double khoiLuong,
                            Double nangLuong, Double protein, Double chatBeo, Double carb, String nguon) {}

    private final JdbcClient db;

    public MonAnController(JdbcClient db) {
        this.db = db;
    }

    @GetMapping("/api/dishes")
    public List<MonAn> danhSach() {
        return db.sql("SELECT * FROM mon_an ORDER BY ten").query((rs, i) -> doc(rs)).list();
    }

    @GetMapping("/api/dishes/{ma}/nutrition")
    public DinhDuong dinhDuong(@PathVariable String ma,
                               @RequestParam(required = false) Double gram,
                               @RequestParam(defaultValue = "vua") String coPhan) {
        MonAn m = db.sql("SELECT * FROM mon_an WHERE ma = :ma").param("ma", ma)
                .query((rs, i) -> doc(rs)).optional()
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Khong co mon nay"));
        if (gram != null && !(gram > 0 && gram <= 2000)) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "So gram phai > 0 va <= 2000");
        }
        double heSo = switch (coPhan) {
            case "nho" -> 0.75;
            case "vua" -> 1.0;
            case "lon" -> 1.25;
            default -> throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "coPhan la nho, vua hoac lon");
        };
        if (!m.coDuLieu()) {
            return new DinhDuong(m.ma(), m.ten(), false, null, null, null, null, null, null);
        }
        double g = gram != null ? gram : m.khoiLuongChuan() * heSo;
        return new DinhDuong(m.ma(), m.ten(), true, lamTron(g), lamTron(m.nangLuong() * g / 100),
                lamTron(m.protein() * g / 100), lamTron(m.chatBeo() * g / 100),
                lamTron(m.carb() * g / 100), m.nguon());
    }

    private static double lamTron(double v) {
        return Math.round(v * 10) / 10.0;
    }

    private static Double so(ResultSet rs, String cot) throws SQLException {
        double v = rs.getDouble(cot);
        return rs.wasNull() ? null : v;
    }

    private static MonAn doc(ResultSet rs) throws SQLException {
        return new MonAn(rs.getString("ma"), rs.getString("ten"), rs.getString("nhom"),
                so(rs, "khoi_luong_chuan"), so(rs, "nang_luong"), so(rs, "protein"),
                so(rs, "chat_beo"), so(rs, "carb"), rs.getString("nguon"));
    }
}
