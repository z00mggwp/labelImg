First version of the maintained fork. The most important changes:

- Drawing a box, zooming or scrolling no longer ends the program on Python 3.10 and newer. The last version on PyPI, 1.8.6, still does that
- An error no longer ends the program. A window shows it, and the boxes stay
- YOLO: the `classes.txt` of a folder is kept. Before, saving replaced it with the predefined classes, and the numbers in all other files meant something else
- YOLO: opening and saving a file does not move boxes any more
- YOLO: blank lines, a confidence value, names in every language and a missing `classes.txt` work
- A label file that cannot be read is reported and kept as `.bak`. Before, it was shown as empty and then replaced
- Clicking another image in the list asks about unsaved boxes, or saves them with auto save
- Images with the same name in different subfolders get their own label file, in a subfolder of the save folder. Before, they replaced each other's labels
- When an image has labels in two formats, the format in use is shown
- `labelImg FOLDER CLASSES SAVE_FOLDER` opens that folder and saves there. Before, labels went to the folder above
- A chosen save folder is kept when another folder is opened, and Cancel changes nothing
- Files are replaced at once, so a full disk does not leave half a file

All changes: [HISTORY.rst](https://github.com/z00mggwp/labelImg/blob/master/HISTORY.rst)

**Windows:** download `labelImg-windows.exe` and start it. Windows may warn that it does not know the program, because it is not signed.
**Linux:** download `labelImg-linux`, then `chmod +x labelImg-linux`.
**macOS and Python users:** `pip install "git+https://github.com/z00mggwp/labelImg@v1.9.0"`

If you used 1.8.6 with images of the same name in different subfolders, their old labels stay in the save folder but are not shown for these images, because nobody can know which image they belong to.
