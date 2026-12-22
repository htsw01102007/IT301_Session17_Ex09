"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


class SellerRanking:
    def __init__(self):
        # _rows: list các cặp [code, rating] luôn được giữ đúng thứ tự xếp hạng (không dùng sort/sorted/insert).
        # _ratings: dict code -> rating để kiểm tra tồn tại và lấy điểm cũ trong O(1).
        self._rows = []
        self._ratings = {}

    @staticmethod
    def _is_valid_rating(rating):
        """Điểm hợp lệ là số thực/nguyên (loại trừ bool) nằm trong đoạn [0, 5]."""
        return not isinstance(rating, bool) and isinstance(rating, (int, float)) and 0 <= rating <= 5

    @staticmethod
    def _comes_before(entry_a, entry_b):
        """Trả True nếu entry_a đứng trước entry_b: điểm cao trước, cùng điểm thì mã nhỏ trước."""
        if entry_a[1] != entry_b[1]:
            return entry_a[1] > entry_b[1]
        return entry_a[0] < entry_b[0]

    def _insert_sorted(self, entry):
        """Chèn entry vào đúng vị trí theo ý tưởng một lượt Insertion sort, O(n)."""
        self._rows.append(None)
        j = len(self._rows) - 2
        while j >= 0 and self._comes_before(entry, self._rows[j]):
            self._rows[j + 1] = self._rows[j]
            j -= 1
        self._rows[j + 1] = entry

    def _remove_by_code(self, code):
        """Loại shop có mã code khỏi _rows để tránh xuất hiện hai lần khi cập nhật, O(n)."""
        for i in range(len(self._rows)):
            if self._rows[i][0] == code:
                self._rows.pop(i)
                return

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        norm = normalize(code)
        if not is_valid_code(norm):
            return f"Mã không hợp lệ: {norm}"
        if not self._is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if norm in self._ratings:  # O(1)
            return f"Shop đã có: {norm}"

        self._ratings[norm] = rating
        self._insert_sorted([norm, rating])  # O(n)
        return f"Đã thêm {norm}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        if not self._is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        norm = normalize(code)
        if norm not in self._ratings:  # O(1)
            return f"Không có shop {norm}"

        old_rating = self._ratings[norm]
        # Phải bỏ khỏi bảng trước rồi mới chèn lại để không bị trùng shop và giữ đúng thứ tự.
        self._remove_by_code(norm)           # O(n)
        self._ratings[norm] = rating
        self._insert_sorted([norm, rating])  # O(n)
        return f"Đã cập nhật {norm}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []
        limit = len(self._rows) if k > len(self._rows) else k
        return [
            f"{i + 1}. {self._rows[i][0]} {self._rows[i][1]} sao"
            for i in range(limit)
        ]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        norm = normalize(code)
        if norm not in self._ratings:  # O(1)
            return f"Không có shop {norm}"
        for i in range(len(self._rows)):
            if self._rows[i][0] == norm:
                return f"{norm} đứng thứ {i + 1}/{len(self._rows)}"


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))
