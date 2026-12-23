.. note:: This fork is no longer actively maintained. The code and releases stay available.

LabelImg
========

.. image:: https://github.com/z00mggwp/labelImg/actions/workflows/ci.yml/badge.svg
        :target: https://github.com/z00mggwp/labelImg/actions/workflows/ci.yml

Draw boxes on images and save them for YOLO, Pascal VOC or CreateML.

.. image:: /readme/images/screen.png
     :alt: LabelImg with a street picture, two cars and a tree in boxes

This is a maintained fork of `LabelImg <https://github.com/HumanSignal/labelImg>`__ by Tzutalin, which is archived. It keeps the same files, keys and settings, and fixes what people report most:

- **It no longer closes while you draw.** The last version on PyPI (1.8.6) ends with ``TypeError: ... unexpected type 'float'`` on Python 3.10 and newer.
- **It no longer spoils your labels.** Saving in YOLO format used to replace ``classes.txt``, clicking another image dropped unsaved boxes, and a label file with an error in it was shown as empty and then replaced.
- **It installs without extra steps.** No ``pyrcc5``, no "No module named libs.resources".

All changes are in `HISTORY.rst <HISTORY.rst>`__. If you need polygons, text, audio or work in a team, look at `Label Studio <https://github.com/HumanSignal/label-studio>`__, which the original authors recommend.

Installation
------------

Windows
~~~~~~~

Download ``labelImg-windows.exe`` from `Releases <https://github.com/z00mggwp/labelImg/releases>`__ and start it. Windows may warn that it does not know the program, because it is not signed.

Linux
~~~~~

Download ``labelImg-linux`` from `Releases <https://github.com/z00mggwp/labelImg/releases>`__, or use pip.

.. code:: shell

    chmod +x labelImg-linux
    ./labelImg-linux

With Python (also macOS)
~~~~~~~~~~~~~~~~~~~~~~~~

Python 3.8 or newer. ``pip install labelImg`` without the address gives you the old version.

.. code:: shell

    pip install "git+https://github.com/z00mggwp/labelImg"
    labelImg
    labelImg [IMAGE_FOLDER] [CLASS_FILE] [SAVE_FOLDER]

From source
~~~~~~~~~~~

.. code:: shell

    git clone https://github.com/z00mggwp/labelImg
    cd labelImg
    pip install "pyqt5!=5.15.12" lxml
    python labelImg.py

After a change in ``resources``, run ``make qt5py3``. The tests: ``python -m unittest discover tests``.


Usage
-----

Steps (PascalVOC)
~~~~~~~~~~~~~~~~~

1. Start the program.
2. Click 'Change default saved annotation folder' in Menu/File
3. Click 'Open Dir'
4. Click 'Create RectBox'
5. Click and release left mouse to select a region to annotate the rect
   box
6. You can use right mouse to drag the rect box to copy or move it

The annotation will be saved to the folder you specify.

You can refer to the below hotkeys to speed up your workflow.

Steps (YOLO)
~~~~~~~~~~~~

1. In ``data/predefined_classes.txt`` define the list of classes that will be used for your training.

2. Start the program.

3. Right below "Save" button in the toolbar, click "PascalVOC" button to switch to YOLO format.

4. You may use Open/OpenDIR to process single or multiple images. When finished with a single image, click save.

A txt file of YOLO format will be saved in the same folder as your image with same name. A file named "classes.txt" is saved to that folder too. "classes.txt" defines the list of class names that your YOLO label refers to.

Note:

- The line number in "classes.txt" is the number in the label files. LabelImg keeps the file that is in the folder and adds new names at the end. If you change the order by hand, all label files change their meaning.

- When saving as YOLO format, "difficult" flag is discarded.

Create pre-defined classes
~~~~~~~~~~~~~~~~~~~~~~~~~~

Write one name on each line of a text file and pass it: ``labelImg IMAGE_FOLDER my_classes.txt``.

The programs from the release page also read ``data/predefined_classes.txt`` in the folder they are in. A folder that already has a ``classes.txt`` with YOLO labels uses that one.

Annotation visualization
~~~~~~~~~~~~~~~~~~~~~~~~

1. Copy the existing lables file to same folder with the images. The labels file name must be same with image file name.

2. Click File and choose 'Open Dir' then Open the image folder.

3. Select image in File List, it will appear the bounding box and label for all objects in that image.

(Choose Display Labels mode in View to show/hide lablels)


Hotkeys
~~~~~~~

+--------------------+--------------------------------------------+
| Ctrl + u           | Load all of the images from a directory    |
+--------------------+--------------------------------------------+
| Ctrl + r           | Change the default annotation target dir   |
+--------------------+--------------------------------------------+
| Ctrl + s           | Save                                       |
+--------------------+--------------------------------------------+
| Ctrl + d           | Copy the current label and rect box        |
+--------------------+--------------------------------------------+
| Ctrl + Shift + d   | Delete the current image                   |
+--------------------+--------------------------------------------+
| Space              | Flag the current image as verified         |
+--------------------+--------------------------------------------+
| w                  | Create a rect box                          |
+--------------------+--------------------------------------------+
| d                  | Next image                                 |
+--------------------+--------------------------------------------+
| a                  | Previous image                             |
+--------------------+--------------------------------------------+
| del                | Delete the selected rect box               |
+--------------------+--------------------------------------------+
| Ctrl++             | Zoom in                                    |
+--------------------+--------------------------------------------+
| Ctrl--             | Zoom out                                   |
+--------------------+--------------------------------------------+
| ↑→↓←               | Keyboard arrows to move selected rect box  |
+--------------------+--------------------------------------------+

**Verify Image:**

When pressing space, the user can flag the image as verified, a green background will appear.
This is used when creating a dataset automatically, the user can then through all the pictures and flag them instead of annotate them.

**Difficult:**

The difficult field is set to 1 indicates that the object has been annotated as "difficult", for example, an object which is clearly visible but difficult to recognize without substantial use of context.
According to your deep neural network implementation, you can include or exclude difficult objects during training.

How to reset the settings
~~~~~~~~~~~~~~~~~~~~~~~~~

In case there are issues with loading the classes, you can either:

1. From the top menu of the labelimg click on Menu/File/Reset All
2. Remove the `.labelImgSettings.pkl` from your home directory. In Linux and Mac you can do:
    `rm ~/.labelImgSettings.pkl`


How to contribute
~~~~~~~~~~~~~~~~~

Issues and pull requests are welcome. Say which system and which version you use. For a bug that loses or changes labels, a small image with its label file helps the most.

License
~~~~~~~

`MIT <LICENSE>`__. Created by Tzutalin with the help of dozens of contributors.

Citation: Tzutalin. LabelImg. Git code (2015). https://github.com/tzutalin/labelImg
