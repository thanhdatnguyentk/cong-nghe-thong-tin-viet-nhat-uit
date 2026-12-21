# Hàm Tính Chi Phí Đặt Phòng Khách Sạn – Kiểm Thử Hộp Đen
## Bài tập 1: Phân vùng tương đương (ECT) & Phân tích giá trị ranh giới (BVA)

---

## 1. Tóm tắt đặc tả

### Đầu vào
| Đầu vào | Kiểu | Phạm vi hợp lệ |
|----------|------|-----------------|
| `numNights` | integer | 1 – 30 |
| `numGuests` | integer | 1 – 6 |
| `roomRate` | integer | ≥ 100.000 VND |
| `isPeakSeason` | boolean | true / false |

### Quy tắc tính toán (theo thứ tự)
1. **Phụ phí theo số khách** (cộng vào `roomRate` mỗi đêm, trước phụ phí cao điểm):
   - 1–2 khách → +0
   - 3–4 khách → +50.000 VND
   - 5–6 khách → +100.000 VND
2. **Chi phí cơ bản** = `numNights × roomRate đã điều chỉnh`
3. **Giảm giá kỳ nghỉ dài**: nếu `numNights ≥ 7` **VÀ** `isPeakSeason = false` → chi phí cơ bản × 0.85
4. **Phụ phí cao điểm**: nếu `isPeakSeason = true` → tổng × 1.2
5. **Làm tròn**: làm tròn **lên** đến số nguyên gần nhất (ceiling)

---

## 2. Phân vùng tương đương

### numNights (Số đêm)
| Mã | Lớp tương đương | Phạm vi | Đại diện |
|----|------------------|---------|----------|
| N1 | Không hợp lệ (dưới) | < 1 (vd: 0, -1) | 0 |
| N2 | Lưu trú ngắn (không giảm giá) | 1 – 6 | 3 |
| N3 | Lưu trú dài (đủ điều kiện giảm giá) | 7 – 30 | 10 |
| N4 | Không hợp lệ (trên) | > 30 (vd: 31) | 31 |

### numGuests (Số khách)
| Mã | Lớp tương đương | Phạm vi | Đại diện |
|----|------------------|---------|----------|
| G1 | Không hợp lệ (dưới) | < 1 (vd: 0) | 0 |
| G2 | Không phụ phí | 1 – 2 | 1 |
| G3 | Phụ phí trung bình (+50k) | 3 – 4 | 3 |
| G4 | Phụ phí cao (+100k) | 5 – 6 | 5 |
| G5 | Không hợp lệ (trên) | > 6 (vd: 7) | 7 |

### roomRate (Giá phòng)
| Mã | Lớp tương đương | Phạm vi | Đại diện |
|----|------------------|---------|----------|
| R1 | Không hợp lệ (dưới mức tối thiểu) | < 100.000 | 50.000 |
| R2 | Hợp lệ cơ bản | = 100.000 | 100.000 |
| R3 | Hợp lệ cao hơn | > 100.000 | 200.000 |

### isPeakSeason (Mùa cao điểm)
| Mã | Lớp tương đương | Giá trị |
|----|------------------|---------|
| P1 | Ngoài cao điểm | false |
| P2 | Cao điểm | true |

---

## 3. Giá trị ranh giới

| Biến | Giá trị ranh giới |
|------|-------------------|
| numNights | 0, **1**, 6, **7**, **30**, 31 |
| numGuests | 0, **1**, **2**, **3**, **4**, **5**, **6**, 7 |
| roomRate | 99.999, **100.000** |

---

## 4. Các trường hợp kiểm thử (≥ 30)

### Công thức tính toán tham khảo
```
adjustedRate = roomRate + phụPhíKhách
chiPhíCơBản = numNights × adjustedRate
nếu (numNights >= 7 VÀ isPeakSeason == false): chiPhíCơBản *= 0.85
nếu (isPeakSeason == true): chiPhíCơBản *= 1.2
tổngChiPhí = ceil(chiPhíCơBản)
```

---

### 4.1 ECT – Các lớp tương đương hợp lệ

| TC# | numNights | numGuests | roomRate | isPeakSeason | Kết quả mong đợi | Giải thích |
|-----|-----------|-----------|----------|--------------|-------------------|------------|
| 1 | 3 | 1 | 100.000 | false | 300.000 | N2, G2, R2, P1 – trường hợp cơ bản, không phụ phí, không giảm giá, không cao điểm |
| 2 | 3 | 1 | 100.000 | true | 360.000 | N2, G2, R2, P2 – mùa cao điểm (+20%) |
| 3 | 3 | 3 | 100.000 | false | 450.000 | N2, G3, R2, P1 – phụ phí khách trung bình (+50k) |
| 4 | 3 | 5 | 100.000 | false | 600.000 | N2, G4, R2, P1 – phụ phí khách cao (+100k) |
| 5 | 10 | 1 | 100.000 | false | 850.000 | N3, G2, R2, P1 – giảm giá kỳ nghỉ dài (×0.85) |
| 6 | 10 | 1 | 100.000 | true | 1.200.000 | N3, G2, R2, P2 – kỳ nghỉ dài + cao điểm (không giảm giá, +20%) |
| 7 | 10 | 3 | 100.000 | false | 1.275.000 | N3, G3, R2, P1 – kỳ nghỉ dài + phụ phí khách TB + giảm giá |
| 8 | 10 | 5 | 100.000 | false | 1.700.000 | N3, G4, R2, P1 – kỳ nghỉ dài + phụ phí khách cao + giảm giá |
| 9 | 10 | 3 | 100.000 | true | 1.800.000 | N3, G3, R2, P2 – kỳ nghỉ dài + phụ phí khách TB + cao điểm (không giảm giá) |
| 10 | 10 | 5 | 100.000 | true | 2.400.000 | N3, G4, R2, P2 – kỳ nghỉ dài + phụ phí khách cao + cao điểm (không giảm giá) |
| 11 | 3 | 1 | 200.000 | false | 600.000 | N2, G2, R3, P1 – giá phòng cao hơn |
| 12 | 10 | 1 | 200.000 | false | 1.700.000 | N3, G2, R3, P1 – giá cao hơn + giảm giá kỳ nghỉ dài |

**Tính toán chi tiết một số trường hợp:**
- **TC5**: adjustedRate = 100.000. Chi phí = 10 × 100.000 = 1.000.000. Giảm giá: 1.000.000 × 0.85 = **850.000**
- **TC7**: adjustedRate = 100.000 + 50.000 = 150.000. Chi phí = 10 × 150.000 = 1.500.000. Giảm giá: 1.500.000 × 0.85 = **1.275.000**
- **TC8**: adjustedRate = 100.000 + 100.000 = 200.000. Chi phí = 10 × 200.000 = 2.000.000. Giảm giá: 2.000.000 × 0.85 = **1.700.000**
- **TC12**: adjustedRate = 200.000. Chi phí = 10 × 200.000 = 2.000.000. Giảm giá: 2.000.000 × 0.85 = **1.700.000**

---

### 4.2 BVA – Kiểm thử giá trị ranh giới

| TC# | numNights | numGuests | roomRate | isPeakSeason | Kết quả mong đợi | Giải thích |
|-----|-----------|-----------|----------|--------------|-------------------|------------|
| 13 | 1 | 1 | 100.000 | false | 100.000 | Ranh giới numNights tối thiểu |
| 14 | 1 | 2 | 100.000 | false | 100.000 | numNights tối thiểu, ranh giới trên G2 |
| 15 | 30 | 1 | 100.000 | false | 2.550.000 | numNights tối đa, giảm giá kỳ nghỉ dài |
| 16 | 30 | 1 | 100.000 | true | 3.600.000 | numNights tối đa, cao điểm, không giảm giá |
| 17 | 6 | 1 | 100.000 | false | 600.000 | numNights ngay dưới ngưỡng giảm giá |
| 18 | 7 | 1 | 100.000 | false | 595.000 | numNights tại ngưỡng giảm giá |
| 19 | 7 | 1 | 100.000 | true | 840.000 | numNights tại ngưỡng, cao điểm (không giảm giá) |
| 20 | 1 | 3 | 100.000 | false | 150.000 | numNights tối thiểu, ranh giới G3 |
| 21 | 1 | 4 | 100.000 | false | 150.000 | numNights tối thiểu, ranh giới trên G3 |
| 22 | 1 | 5 | 100.000 | false | 200.000 | numNights tối thiểu, ranh giới G4 |
| 23 | 1 | 6 | 100.000 | false | 200.000 | numNights tối thiểu, ranh giới trên G4 |
| 24 | 1 | 2 | 100.000 | true | 120.000 | numNights tối thiểu, ranh giới G2→G3, cao điểm |
| 25 | 30 | 6 | 100.000 | false | 5.100.000 | numNights tối đa + numGuests tối đa + giảm giá |
| 26 | 30 | 6 | 100.000 | true | 7.200.000 | numNights tối đa + numGuests tối đa + cao điểm |
| 27 | 1 | 1 | 100.000 | true | 120.000 | Tất cả tối thiểu + cao điểm |

**Tính toán chi tiết:**
- **TC15**: Chi phí = 30 × 100.000 = 3.000.000. Giảm giá: 3.000.000 × 0.85 = **2.550.000**
- **TC18**: Chi phí = 7 × 100.000 = 700.000. Giảm giá: 700.000 × 0.85 = **595.000**
- **TC25**: adjustedRate = 200.000. Chi phí = 30 × 200.000 = 6.000.000. Giảm giá: 6.000.000 × 0.85 = **5.100.000**
- **TC26**: adjustedRate = 200.000. Chi phí = 30 × 200.000 = 6.000.000. Cao điểm: 6.000.000 × 1.2 = **7.200.000**

---

### 4.3 ECT – Các lớp tương đương không hợp lệ

| TC# | numNights | numGuests | roomRate | isPeakSeason | Kết quả mong đợi | Giải thích |
|-----|-----------|-----------|----------|--------------|-------------------|------------|
| 28 | 0 | 1 | 100.000 | false | Lỗi / Không hợp lệ | N1 – numNights dưới mức tối thiểu |
| 29 | -1 | 1 | 100.000 | false | Lỗi / Không hợp lệ | N1 – numNights âm |
| 30 | 31 | 1 | 100.000 | false | Lỗi / Không hợp lệ | N4 – numNights trên mức tối đa |
| 31 | 3 | 0 | 100.000 | false | Lỗi / Không hợp lệ | G1 – numGuests dưới mức tối thiểu |
| 32 | 3 | 7 | 100.000 | false | Lỗi / Không hợp lệ | G5 – numGuests trên mức tối đa |
| 33 | 3 | 1 | 50.000 | false | Lỗi / Không hợp lệ | R1 – roomRate dưới mức tối thiểu |
| 34 | 3 | 1 | 99.999 | false | Lỗi / Không hợp lệ | R1 – roomRate ngay dưới ranh giới tối thiểu |

---

### 4.4 Các trường hợp kết hợp & biên bổ sung

| TC# | numNights | numGuests | roomRate | isPeakSeason | Kết quả mong đợi | Giải thích |
|-----|-----------|-----------|----------|--------------|-------------------|------------|
| 35 | 7 | 4 | 100.000 | false | 892.500 | Ngưỡng giảm giá + ranh giới trên G3 |
| 36 | 7 | 6 | 100.000 | true | 1.680.000 | Ngưỡng giảm giá + ranh giới trên G4 + cao điểm |
| 37 | 7 | 2 | 200.000 | false | 1.190.000 | Giảm giá + giá phòng cao + ranh giới trên G2 |
| 38 | 6 | 4 | 100.000 | true | 1.080.000 | Ngay dưới ngưỡng giảm giá + G3 + cao điểm |
| 39 | 15 | 3 | 150.000 | false | 2.550.000 | Trung bình tất cả giá trị hợp lệ, có giảm giá |
| 40 | 1 | 6 | 100.000 | true | 240.000 | Số đêm tối thiểu + số khách tối đa + cao điểm |

**Tính toán chi tiết:**
- **TC35**: adjustedRate = 150.000. Chi phí = 7 × 150.000 = 1.050.000. Giảm giá: 1.050.000 × 0.85 = **892.500**
- **TC36**: adjustedRate = 200.000. Chi phí = 7 × 200.000 = 1.400.000. Cao điểm: 1.400.000 × 1.2 = **1.680.000**
- **TC37**: adjustedRate = 200.000. Chi phí = 7 × 200.000 = 1.400.000. Giảm giá: 1.400.000 × 0.85 = **1.190.000**
- **TC38**: adjustedRate = 150.000. Chi phí = 6 × 150.000 = 900.000. Cao điểm: 900.000 × 1.2 = **1.080.000**
- **TC39**: adjustedRate = 150.000 + 50.000 = 200.000. Chi phí = 15 × 200.000 = 3.000.000. Giảm giá: 3.000.000 × 0.85 = **2.550.000**
- **TC40**: adjustedRate = 200.000. Chi phí = 1 × 200.000 = 200.000. Cao điểm: 200.000 × 1.2 = **240.000**

---

## 5. Tóm tắt độ phủ

| Kỹ thuật | Độ phủ |
|----------|--------|
| **ECT – Hợp lệ** | Tất cả các lớp tương đương hợp lệ cho cả 4 đầu vào đều được phủ |
| **ECT – Không hợp lệ** | Tất cả các lớp không hợp lệ cho numNights, numGuests, roomRate đều được phủ |
| **BVA** | Tất cả giá trị ranh giới: 0/1/6/7/30/31 cho numNights; 0/1/2/3/4/5/6/7 cho numGuests; 99.999/100.000 cho roomRate |
| **Kết hợp** | Các tương tác chính: phụ phí khách × cao điểm, giảm giá × cao điểm, giảm giá × phụ phí khách |
| **Tổng cộng** | **40 trường hợp kiểm thử** (33 hợp lệ + 7 không hợp lệ) |
