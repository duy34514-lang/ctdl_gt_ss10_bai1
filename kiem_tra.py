"""Tự kiểm tra bài làm. Chạy: python kiem_tra.py hoặc python -m pytest -v kiem_tra.py"""
import time
from cskh_uu_tien import PriorityDesk, serve_all


def test_vi_du_uu_tien_va_chong_bo_quen():
    desk = PriorityDesk()
    for code in ("T1", "T2"):
        assert desk.add(code) is True
    for code in ("V1", "V2", "V3", "V4", "V5"):
        assert desk.add(code, is_vip=True) is True
    assert desk.waiting() == (5, 2)
    assert serve_all(desk) == ["V1", "V2", "V3", "T1", "V4", "V5", "T2"]
    assert desk.waiting() == (0, 0)


def test_chi_co_vip():
    desk = PriorityDesk()
    for k in range(5):
        assert desk.add(f"V{k}", is_vip=True) is True
    assert serve_all(desk) == ["V0", "V1", "V2", "V3", "V4"]


def test_chi_co_khach_thuong():
    desk = PriorityDesk()
    for code in ("T1", "T2", "T3"):
        assert desk.add(code) is True
    assert serve_all(desk) == ["T1", "T2", "T3"]


def test_bay_3_vip_lien_tiep_khi_thuong_rong_roi_thuong_den():
    desk = PriorityDesk()
    for code in ("V1", "V2", "V3", "V4"):
        desk.add(code, is_vip=True)
    assert [desk.serve() for _ in range(4)] == ["V1", "V2", "V3", "V4"]
    desk.add("V5", is_vip=True)
    desk.add("T1", is_vip=False)
    assert desk.serve() == "T1"
    assert desk.serve() == "V5"
    assert desk.serve() is None


def test_them_trung_cung_hang_va_khac_hang():
    desk = PriorityDesk()
    assert desk.add("V1", is_vip=True) is True
    assert desk.add("V1", is_vip=True) is False
    assert desk.add("V1", is_vip=False) is False
    assert desk.add("T1", is_vip=False) is True
    assert desk.add("T1", is_vip=True) is False
    assert desk.waiting() == (1, 1)
    assert desk.serve() == "V1"
    assert desk.add("V1", is_vip=True) is True


def test_hang_rong_va_waiting():
    desk = PriorityDesk()
    assert desk.waiting() == (0, 0)
    assert desk.serve() is None
    assert serve_all(desk) == []


def test_hieu_nang_100000_khach():
    desk = PriorityDesk()
    start = time.perf_counter()
    for i in range(50000):
        desk.add(f"V{i}", is_vip=True)
        desk.add(f"T{i}", is_vip=False)
    served = serve_all(desk)
    elapsed = time.perf_counter() - start
    assert len(served) == 100000
    assert served[0:4] == ["V0", "V1", "V2", "T0"]
    assert desk.waiting() == (0, 0)
    assert elapsed < 2.0, f"Quá chậm: {elapsed:.3f}s"


CHECKS = [
    ("ví dụ mẫu ưu tiên VIP nhưng không bỏ quên khách thường", test_vi_du_uu_tien_va_chong_bo_quen),
    ("chỉ có khách VIP liên tiếp", test_chi_co_vip),
    ("chỉ có khách thường", test_chi_co_khach_thuong),
    ("bẫy 3: >= 3 VIP liên tiếp khi hàng thường rỗng rồi khách thường mới đến", test_bay_3_vip_lien_tiep_khi_thuong_rong_roi_thuong_den),
    ("chặn thêm trùng mã trong cùng hàng và khác hàng", test_them_trung_cung_hang_va_khac_hang),
    ("hàng rỗng và waiting", test_hang_rong_va_waiting),
    ("hiệu năng 100.000 khách dưới 2 giây", test_hieu_nang_100000_khach),
]


if __name__ == "__main__":
    passed = 0
    for name, check in CHECKS:
        try:
            check()
            print("ĐẠT      |", name)
            passed += 1
        except NotImplementedError:
            print("CHƯA LÀM |", name)
        except AssertionError as error:
            print("CHƯA ĐẠT |", name, "-", error)
        except Exception as error:
            print("LỖI      |", name, "-", type(error).__name__, error)
    print(f"Kết quả: {passed}/{len(CHECKS)} mục đạt")
