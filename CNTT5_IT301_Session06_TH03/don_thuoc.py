"""Nghiệp vụ danh sách đơn đặt thuốc online trong ngày của Pharmacity.

Mỗi đơn là một list [mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]. Các thao tác dọn danh sách làm TẠI CHỖ
(sửa chính list, không tạo list mới), trong MỘT lượt duyệt, không gọi pop/remove/insert trong vòng lặp.
"""

SAMPLE = [
    ["PC1001", "MOI", 120000], ["PC1002", "HUY", 45000], ["PC1003", "MOI", 89000], ["PC1003", "MOI", 89000],
    ["PC1004", "HUY", 230000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1006", "MOI", 310000],
]


def make_orders():
    """Có sẵn. Trả về bản sao danh sách mẫu (có đơn hủy và đơn bị gửi trùng liền nhau)."""
    return [o[:] for o in SAMPLE]


def money(amount):
    """Có sẵn. 120000 -> "120.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_order(orders, code, amount_text):
    """Thêm đơn mới trạng thái "MOI" vào cuối. Lỗi: "Mã đơn phải có dạng PC và 4 chữ số", "Số tiền phải là số nguyên dương"."""
    # Kiểm tra mã đơn: PC + 4 chữ số
    import re
    if not re.fullmatch(r"PC\d{4}", code.strip().upper()):
        raise ValueError("Mã đơn phải có dạng PC và 4 chữ số")
    
    # Kiểm tra số tiền: số nguyên dương
    try:
        amount = int(amount_text.strip())
        if amount <= 0:
            raise ValueError
    except ValueError:
        raise ValueError("Số tiền phải là số nguyên dương")
    
    # Thêm đơn mới
    order = [code.strip().upper(), "MOI", amount]
    orders.append(order)
    return order


def cancel_order(orders, code):
    """Chuyển mọi đơn có mã code đang "MOI" sang "HUY", trả về số đơn đã hủy; không có đơn nào để hủy báo
    ValueError("Không có đơn <MÃ> đang chờ")."""
    code = code.strip().upper()
    cancelled = 0
    for order in orders:
        if order[0] == code and order[1] == "MOI":
            order[1] = "HUY"
            cancelled += 1
    
    if cancelled == 0:
        raise ValueError(f"Không có đơn {code} đang chờ")
    return cancelled


def compact(orders):
    """Dồn các đơn "MOI" lên đầu, giữ nguyên thứ tự giữa chúng; các đơn "HUY" về cuối (thứ tự giữa chúng không quan trọng).
    Tại chỗ, một lượt. Trả về bộ (số đơn "MOI", số lần gán phần tử vào list)."""
    write_idx = 0
    assigns = 0
    
    # Duyệt một lượt: gặp MOI thì đổi chỗ với vị trí write_idx (partition ổn định cho MOI)
    for read_idx in range(len(orders)):
        if orders[read_idx][1] == "MOI":
            if write_idx != read_idx:
                # Hoán đổi: MOI lên đầu, HUY (hoặc phần tử khác) về sau
                orders[write_idx], orders[read_idx] = orders[read_idx], orders[write_idx]
                assigns += 2  # Hai lần gán vào list
            write_idx += 1
    
    # Số đơn MOI
    moi_count = write_idx
    
    return moi_count, assigns


def drop_cancelled(orders):
    """Bỏ mọi đơn "HUY" khỏi danh sách (tại chỗ: dồn rồi cắt phần đuôi một lần), trả về số đơn đã bỏ."""
    # Gọi compact để dồn MOI lên đầu
    moi_count, _ = compact(orders)
    
    # Số đơn bị bỏ = tổng - số MOI
    dropped = len(orders) - moi_count
    
    # Cắt phần đuôi một lần (chỉ xóa các đơn HUY đã được dồn về cuối)
    if dropped > 0:
        del orders[moi_count:]
    
    return dropped


def merge_duplicates(orders):
    """Gộp các đơn liền nhau có cùng mã (hệ thống gửi trùng): giữ đơn đầu tiên của mỗi nhóm liền nhau. Tại chỗ, một lượt.
    Trả về số đơn đã bỏ."""
    if not orders:
        return 0
    
    write_idx = 1  # Đơn đầu tiên luôn giữ
    dropped = 0
    
    for read_idx in range(1, len(orders)):
        # So sánh mã đơn hiện tại với đơn trước đó (đã được giữ)
        if orders[read_idx][0] != orders[write_idx - 1][0]:
            # Không trùng -> giữ đơn này
            if write_idx != read_idx:
                orders[write_idx] = orders[read_idx]
            write_idx += 1
        else:
            # Trùng liền nhau -> bỏ
            dropped += 1
    
    # Cắt phần đuôi
    if dropped > 0:
        del orders[write_idx:]
    
    return dropped


def reverse_in_place(orders):
    """Đảo ngược thứ tự danh sách tại chỗ bằng hai chỉ số đi từ hai đầu vào giữa; không dùng reverse(), [::-1], reversed()."""
    left = 0
    right = len(orders) - 1
    
    while left < right:
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1