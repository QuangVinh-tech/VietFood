package com.vietfood.backend;

import ai.onnxruntime.OrtException;
import java.awt.image.BufferedImage;
import java.io.IOException;
import javax.imageio.ImageIO;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

@RestController
public class NhanDienController {

    private final NhanDienService service;

    public NhanDienController(NhanDienService service) {
        this.service = service;
    }

    @PostMapping("/api/recognitions")
    public NhanDienService.KetQua nhanDien(@RequestParam("anh") MultipartFile tep) throws IOException, OrtException {
        byte[] dau = tep.getBytes();
        boolean jpg = dau.length > 3 && (dau[0] & 255) == 0xFF && (dau[1] & 255) == 0xD8;
        boolean png = dau.length > 8 && (dau[0] & 255) == 0x89 && dau[1] == 'P' && dau[2] == 'N' && dau[3] == 'G';
        if (!jpg && !png) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Chi nhan anh JPG hoac PNG");
        }
        BufferedImage anh = ImageIO.read(tep.getInputStream());
        if (anh == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Khong doc duoc anh");
        }
        return service.nhanDien(anh);
    }
}
