History
=======

Unreleased
----------

* Does not install PyQt5 5.15.12 (2026-12-22), with which the program ends at the start because it does not find its Qt platform plugin

1.9.0 (2026-12-22)
------------------

First version of the maintained fork.

* Drawing a box, zooming or scrolling no longer ends the program on Python 3.10 and newer. The last version on PyPI, 1.8.6, still does that
* An error no longer ends the program. A window shows it, and the boxes stay
* YOLO: the ``classes.txt`` of a folder is kept. Before, saving replaced it with the predefined classes, and the numbers in all other files meant something else
* YOLO: opening and saving a file does not move boxes any more
* YOLO: blank lines, a confidence value, names in every language and a missing ``classes.txt`` work
* A label file that cannot be read is reported and kept as ``.bak``. Before, it was shown as empty and then replaced
* Clicking another image in the list asks about unsaved boxes, or saves them with auto save
* Images with the same name in different subfolders get their own label file, in a subfolder of the save folder. Before, they replaced each other's labels
* When an image has labels in two formats, the format in use is shown
* ``labelImg FOLDER CLASSES SAVE_FOLDER`` opens that folder and saves there. Before, labels went to the folder above
* A chosen save folder is kept when another folder is opened, and Cancel changes nothing
* Files are replaced at once, so a full disk does not leave half a file
* The file list shows a tick at images that have labels
* Deleting an image asks first and uses the trash
* Copying the boxes of the previous image keeps the ones that are there
* New label names can be chosen as the default label. A label can have one letter
* A broken image does not send you back to the first one
* Duplicated boxes count as a change, so they are not lost
* Ctrl+Shift+S is Save As. Single Class Mode has Ctrl+Shift+K, because both had the same keys and neither worked
* Installing needs no ``pyrcc5``. "No module named libs.resources" is gone
* The first window is large enough to see the image
* Programs for Windows and Linux on the release page


1.8.6 (2021-10-10)
------------------

* Display box width and height


1.8.5 (2021-04-11)
------------------

* Merged a couple of PRs
* Fixed issues
* Support CreateML format


1.8.4 (2020-11-04)
------------------

* Merged a couple of PRs
* Fixed issues

1.8.2 (2018-12-02)
------------------

* Fix pip depolyment issue


1.8.1 (2018-12-02)
------------------

* Fix issues
* Support zh-Tw strings


1.8.0 (2018-10-21)
------------------

* Support drawing sqaure rect
* Add item single click slot
* Fix issues

1.7.0 (2018-05-18)
------------------

* Support YOLO
* Fix minor issues


1.6.1 (2018-04-17)
------------------

* Fix issue

1.6.0 (2018-01-29)
------------------

* Add more pre-defined labels
* Show cursor pose in status bar
* Fix minor issues

1.5.2 (2017-10-24)
------------------

* Assign different colors to different lablels

1.5.1 (2017-9-27)
------------------

* Show a autosaving dialog

1.5.0 (2017-9-14)
------------------

* Fix the issues
* Add feature: Draw a box easier


1.4.3 (2017-08-09)
------------------

* Refactor setting
* Fix the issues


1.4.0 (2017-07-07)
------------------

* Add feature: auto saving
* Add feature: single class mode
* Fix the issues

1.3.4 (2017-07-07)
------------------

* Fix issues and improve zoom-in

1.3.3 (2017-05-31)
------------------

* Fix issues

1.3.2 (2017-05-18)
------------------

* Fix issues


1.3.1 (2017-05-11)
------------------

* Fix issues

1.3.0 (2017-04-22)
------------------

* Fix issues
* Add difficult tag
* Create new files for pypi

1.2.3 (2017-04-22)
------------------

* Fix issues

1.2.2 (2017-01-09)
------------------

* Fix issues
