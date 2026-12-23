"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    cleaned = str(text).strip().upper()
    if len(cleaned) < 2:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    row_str = cleaned[:-1]
    letter = cleaned[-1]
    if not row_str.isdigit() or letter not in "ABCDEF":
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    row = int(row_str)
    if not (1 <= row <= 40) or str(row) != row_str:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return row, letter


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    cleaned = str(name).strip().lower()
    for idx, group_name in enumerate(GROUPS):
        if group_name.lower() == cleaned:
            return idx
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    clean_ticket = str(ticket).strip().upper()
    if len(clean_ticket) != 6 or clean_ticket[:2] != "VJ" or not clean_ticket[2:].isdigit():
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")

    if any(p[0].upper() == clean_ticket for p in passengers):
        raise ValueError(f"Hành khách đã check-in: {clean_ticket}")

    rank = group_rank(group)
    clean_group = GROUPS[rank]

    row, letter = parse_seat(seat)
    clean_seat = f"{row}{letter}"
    if any(p[2].upper() == clean_seat for p in passengers):
        raise ValueError(f"Ghế {clean_seat} đã có người")

    passengers.append([clean_ticket, clean_group, clean_seat])
    return clean_ticket


def _boarding_key(passenger):
    """Khóa so sánh 3 tiêu chí: (hạng nhóm tăng, -hàng ghế giảm, chữ ghế tăng)."""
    rank = group_rank(passenger[1])
    row, letter = parse_seat(passenger[2])
    return (rank, -row, letter)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    # Sao chép sâu danh sách check-in để giữ nguyên danh sách gốc
    result = [p[:] for p in passengers]
    for i in range(1, len(result)):
        current = result[i]
        current_key = _boarding_key(current)
        j = i - 1
        # Dịch sang phải các hành khách có khóa lớn hơn (lên máy bay sau)
        while j >= 0 and _boarding_key(result[j]) > current_key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    total = len(passengers)
    if total == 0:
        raise ValueError("Không còn khách chờ")

    try:
        k = int(str(k_text).strip())
    except ValueError:
        raise ValueError(f"Số khách phải từ 1 đến {total}")
    if not (1 <= k <= total):
        raise ValueError(f"Số khách phải từ 1 đến {total}")

    ordered = boarding_order(passengers)
    invited_tickets = [p[0] for p in ordered[:k]]
    invited_set = set(invited_tickets)
    # Xóa tại chỗ các hành khách vừa được mời ra khỏi danh sách chờ
    passengers[:] = [p for p in passengers if p[0] not in invited_set]
    return invited_tickets
