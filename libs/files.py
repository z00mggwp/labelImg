import locale
import os


def read_text(path):
    """Reads UTF-8, and what older versions wrote in the encoding of the system."""
    with open(path, 'rb') as f:
        data = f.read()
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = data.decode(locale.getpreferredencoding(False))
    return text.replace('\r\n', '\n')


def write_text(path, text):
    """Replaces the file at once, so that an error on the way leaves the old one as it was."""
    path = os.path.realpath(path)
    temp = path + '.tmp'
    try:
        with open(temp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        os.replace(temp, path)
    except BaseException:
        if os.path.isfile(temp):
            os.remove(temp)
        raise


def keep_copy(path):
    """Renames a file to .bak, or .bak2 and so on when that exists."""
    number = 1
    while True:
        copy = path + '.bak' + (str(number) if number > 1 else '')
        if not os.path.exists(copy):
            os.replace(path, copy)
            return copy
        number += 1
