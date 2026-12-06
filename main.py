"""Giao diện dòng lệnh J&T Express."""
from van_don import (clean, is_valid, make_code, make_parcels,
                     invalid_codes, receive, _valid_format, FORMAT_ERROR)

MENU = '''===== J&T EXPRESS - BƯU CỤC THỦ ĐỨC =====
1. Kiểm tra mã vận đơn
2. Nhận đơn
3. Kiểm tra lô mã của đối tác
4. Xem đơn đã nhận
5. Thoát'''


def check_menu():
    print('1. Kiểm tra một mã  2. Tính chữ số kiểm tra')
    choice = input('Chọn: ').strip()
    if choice == '1':
        code = clean(input('Mã vận đơn: '))
        if not _valid_format(code):
            raise ValueError(FORMAT_ERROR)
        if is_valid(code):
            print(f'Mã {code} hợp lệ.')
        else:
            print(f'Mã {code} sai chữ số kiểm tra.')
    elif choice == '2':
        digits = input('9 chữ số đầu: ')
        print(f'Mã đầy đủ: {make_code(digits)}')
    else:
        print('Lựa chọn không hợp lệ.')


def _split_codes(text):
    """Tách lô mã bằng đệ quy; giữ phần tử rỗng trong lô không rỗng."""
    first, sep, rest = text.partition(',')
    if not sep:
        return [first.strip()]
    return [first.strip()] + _split_codes(rest)


def check_batch():
    text = input('Nhập các mã cách nhau bởi dấu phẩy: ')
    codes = _split_codes(text) if text.strip() else []
    bad = invalid_codes(codes)
    print(f'Hợp lệ {len(codes) - len(bad)}/{len(codes)} mã.')
    if bad:
        print('Mã sai: ' + ', '.join(bad))


def show_parcels(parcels, index=0):
    if index == len(parcels):
        return
    code, receiver = parcels[index]
    print(f'{index + 1}. {code} - {receiver}')
    show_parcels(parcels, index + 1)


def main():
    parcels = make_parcels()
    # Vòng lặp chỉ điều khiển menu, không xử lý chuỗi hoặc lô mã.
    while True:
        print(MENU)
        try:
            choice = input('Chọn chức năng (1-5): ').strip()
            if choice == '1':
                check_menu()
            elif choice == '2':
                code = input('Mã vận đơn: ')
                receiver = input('Người nhận: ')
                code = receive(parcels, code, receiver)
                print(f'Đã nhận đơn {code}.')
            elif choice == '3':
                check_batch()
            elif choice == '4':
                show_parcels(parcels)
                print(f'Tổng: {len(parcels)} đơn.')
            elif choice == '5':
                print('Tạm biệt!')
                break
            else:
                print('Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.')
        except ValueError as exc:
            print(f'Lỗi: {exc}')
        except RecursionError:
            print('Lỗi: Dữ liệu quá dài để xử lý bằng đệ quy.')
        except (EOFError, KeyboardInterrupt):
            print('\nTạm biệt!')
            break
        print()


if __name__ == '__main__':
    main()
