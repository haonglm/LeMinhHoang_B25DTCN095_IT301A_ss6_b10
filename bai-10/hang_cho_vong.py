"""Hàng chờ đơn GrabFood tại bếp trung tâm, cố định số chỗ."""


class KitchenQueue:
    """Hàng chờ đơn có tối đa capacity đơn; đơn vào trước được nấu trước."""

    def __init__(self, capacity):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("Sức chứa phải là số nguyên dương")
        self._data = [None] * capacity        # vùng lưu trữ cố định, không thêm bớt ô
        self._capacity = capacity
        self._head = 0                        # chỉ số ô chứa đơn đứng đầu hàng
        self._tail = 0                        # chỉ số ô kế tiếp sẽ ghi đơn mới
        self._size = 0                        # số đơn đang chờ hiện tại

    def size(self):
        """Số đơn đang chờ."""
        return self._size                     # O(1): đọc trực tiếp số phần tử hiện có

    def is_full(self):
        """True nếu đã đủ capacity đơn."""
        return self._size == self._capacity   # O(1)

    def enqueue(self, code):
        """Thêm đơn vào cuối hàng; trả True, hoặc False nếu hàng đã đầy."""
        if self.is_full():
            return False                      # hàng đầy, giữ nguyên vùng lưu trữ
        self._data[self._tail] = code
        # Quay vòng về đầu vùng khi chạm ô cuối -> O(1), không dồn phần tử
        self._tail = (self._tail + 1) % self._capacity
        self._size += 1
        return True

    def dequeue(self):
        """Lấy và xóa đơn đứng đầu; hàng rỗng trả None. O(1), không dịch phần tử."""
        if self._size == 0:
            return None
        order_code = self._data[self._head]
        self._data[self._head] = None         # giải phóng tham chiếu để tránh giữ thừa
        # Dịch con trỏ đầu hàng vòng quanh modulo capacity -> O(1)
        self._head = (self._head + 1) % self._capacity
        self._size -= 1
        return order_code

    def peek(self):
        """Đơn đứng đầu mà không xóa; rỗng trả None."""
        if self._size == 0:
            return None
        return self._data[self._head]         # O(1)

    def to_list(self):
        """List các đơn từ đầu hàng tới cuối hàng."""
        result = []
        idx = self._head
        for _ in range(self._size):
            result.append(self._data[idx])
            idx = (idx + 1) % self._capacity
        return result


if __name__ == "__main__":
    q = KitchenQueue(3)
    print("Thêm 4 đơn:", [q.enqueue(c) for c in ("GF1", "GF2", "GF3", "GF4")])
    print("Nấu:", q.dequeue(), "| đầu hàng:", q.peek(), "| hàng:", q.to_list())
    print("Thêm GF5:", q.enqueue("GF5"), "| hàng:", q.to_list(), "| đầy:", q.is_full())
    print("Nấu hết:", [q.dequeue() for _ in range(4)], "| còn:", q.size())
    big = KitchenQueue(50)
    served = 0
    for k in range(200000):
        big.enqueue(f"GF{k}")
        if big.size() > 40:
            big.dequeue()
            served += 1
    print("200.000 đơn, đã nấu:", served, "| đang chờ:", big.size(), "| đầu hàng:", big.peek())