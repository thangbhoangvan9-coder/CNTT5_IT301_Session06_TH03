# Phân tích và thiết kế: dọn đơn Pharmacity

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách đơn | `orders` (list) | Mỗi đơn: `<i>. <mã> \| <trạng thái> \| <tiền>`<br>Cuối: `Tổng: <n> đơn` | Rỗng: `Chưa có đơn nào.` |
| 2. Nhận đơn | Mã đơn (str), Số tiền (str) | `Đã nhận đơn <MÃ>.` | Mã sai: `Lỗi: Mã đơn phải có dạng PC và 4 chữ số`<br>Số tiền sai: `Lỗi: Số tiền phải là số nguyên dương` |
| 3. Hủy đơn | Mã đơn (str) | `Đã hủy <k> đơn.` | Không có đơn chờ: `Lỗi: Không có đơn <MÃ> đang chờ` |
| 4.1 Bỏ đơn hủy | - | `Đã bỏ <k> đơn hủy. Còn <n> đơn.` | - |
| 4.2 Gộp đơn trùng | - | `Đã gộp <k> đơn trùng. Còn <n> đơn.` | - |
| 4.3 Đảo thứ tự | - | `Đã đảo thứ tự danh sách.` | - |
| Menu chính sai | - | - | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| Menu phụ sai | - | - | `Lựa chọn không hợp lệ.` |
| 5. Thoát | - | `Đã chốt danh sách đơn. Tạm biệt!` | - |

## 2. Luồng chương trình

```
KHỞI TẠO orders = make_orders()
LẶP VÔ TẬN:
    IN menu chính
    ĐỌC lựa chọn
    NẾU 1: GỌI show_orders(orders)
    NẾU 2: 
        ĐỌC mã đơn, số tiền
        THỬ add_order(orders, mã, tiền)
        THÀNH CÔNG: IN "Đã nhận đơn <MÃ>."
        THẤT BẠI: IN "Lỗi: <thông báo>"
    NẾU 3:
        ĐỌC mã đơn
        THỬ cancel_order(orders, mã)
        THÀNH CÔNG: IN "Đã hủy <k> đơn."
        THẤT BẠI: IN "Lỗi: <thông báo>"
    NẾU 4:
        IN menu phụ
        ĐỌC thao tác
        NẾU 1: dropped = drop_cancelled(orders); IN "Đã bỏ <dropped> đơn hủy. Còn <len(orders)> đơn."
        NẾU 2: dropped = merge_duplicates(orders); IN "Đã gộp <dropped> đơn trùng. Còn <len(orders)> đơn."
        NẾU 3: reverse_in_place(orders); IN "Đã đảo thứ tự danh sách."
        KHÁC: IN "Lựa chọn không hợp lệ."
    NẾU 5: IN "Đã chốt danh sách đơn. Tạm biệt!"; THOÁT
    KHÁC: IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Chạy tay compact

Danh sách mẫu 9 đơn (chỉ số 0-8):
```
0: PC1001 MOI 120000
1: PC1002 HUY 45000
2: PC1003 MOI 89000
3: PC1003 MOI 89000
4: PC1004 HUY 230000
5: PC1005 MOI 56000
6: PC1005 MOI 56000
7: PC1005 MOI 56000
8: PC1006 MOI 310000
```

| Chỉ số đọc (read_idx) | Chỉ số ghi (write_idx) | Phần tử đọc được | Thao tác | Danh sách sau bước (chỉ ghi mã) | Số lần gán (assigns) |
|---|---|---|---|---|---|
| 0 | 0 | PC1001 MOI | Giữ nguyên (write_idx == read_idx) | PC1001 | 0 |
| 1 | 0 | PC1002 HUY | Bỏ qua (không phải MOI) | PC1001 | 0 |
| 2 | 1 | PC1003 MOI | Gán orders[1] = orders[2] | PC1001, PC1003 | 1 |
| 3 | 2 | PC1003 MOI | Gán orders[2] = orders[3] | PC1001, PC1003, PC1003 | 2 |
| 4 | 2 | PC1004 HUY | Bỏ qua | PC1001, PC1003, PC1003 | 2 |
| 5 | 3 | PC1005 MOI | Gán orders[3] = orders[5] | PC1001, PC1003, PC1003, PC1005 | 3 |
| 6 | 4 | PC1005 MOI | Gán orders[4] = orders[6] | PC1001, PC1003, PC1003, PC1005, PC1005 | 4 |
| 7 | 5 | PC1005 MOI | Gán orders[5] = orders[7] | PC1001, PC1003, PC1003, PC1005, PC1005, PC1005 | 5 |
| 8 | 6 | PC1006 MOI | Gán orders[6] = orders[8] | PC1001, PC1003, PC1003, PC1005, PC1005, PC1005, PC1006 | 6 |

Kết quả: `kept = 7`, `assigns = 6`, 7 đơn MOI ở đầu (PC1001, PC1003, PC1003, PC1005, PC1005, PC1005, PC1006), 2 đơn HUY ở cuối (PC1002, PC1004 - thứ tự không quan trọng).

## 4. remove trong vòng lặp và dồn tại chỗ

| Cách | Số phần tử bị dịch | Big-O |
|---|---|---|
| `remove` trong vòng lặp | Mỗi lần `remove` dịch trung bình O(n) phần tử. Với k đơn hủy, tổng là O(k·n). Trường hợp xấu: n/2 đơn HUY xen kẽ → dịch ~n²/4 phần tử. | O(n²) |
| Dồn tại chỗ (compact + del) | Mỗi phần tử được đọc 1 lần, gán tối đa 1 lần. Cuối cùng `del orders[k:]` xóa phần đuôi 1 lần (O(1) trong CPython vì chỉ điều chỉnh size). Tổng số lần dịch/gán = n. | O(n) |

**Vì sao `del orders[k:]` ở cuối chỉ chạy một lần là chấp nhận được?**
- `del orders[k:]` trong CPython chỉ cập nhật độ dài list và giải phóng tham chiếu đến các phần tử bị xóa, không cần dịch chuyển các phần tử còn lại (vì các phần tử muốn giữ đã được dồn lên đầu từ 0 đến k-1). Do đó nó chạy trong O(1) amortized / O(k) cho việc giảm reference count, không phải O(n) dịch chuyển. Tổng độ phức tạp của `drop_cancelled` là O(n) (compact) + O(1) (del) = O(n).