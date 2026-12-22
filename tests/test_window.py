"""Uses the real window the way a person does: open a folder, draw, save, go on."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PyQt5.QtCore import QEvent, QFile, QPointF, Qt
from PyQt5.QtGui import QImage, QMouseEvent
from PyQt5.QtWidgets import QApplication, QFileDialog, QMessageBox
from xml.etree import ElementTree

import labelImg
from libs.labelDialog import LabelDialog
from libs.labelFile import LabelFileFormat

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = QApplication.instance() or QApplication([])


class WindowTest(unittest.TestCase):

    def setUp(self):
        base = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, base, True)
        self.dir = os.path.join(base, 'images')  # 1.8.6 wrote to the folder above
        os.mkdir(self.dir)
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        self.patch(mock.patch.dict(os.environ, HOME=home, USERPROFILE=home))
        # PyQt aborts the process on an error in a slot unless there is a hook
        self.errors = []
        self.patch(mock.patch.object(sys, 'excepthook', lambda *e: self.errors.append(e)))
        self.warning = self.patch(mock.patch.object(QMessageBox, 'warning', return_value=QMessageBox.Cancel))
        self.critical = self.patch(mock.patch.object(QMessageBox, 'critical'))
        self.patch(mock.patch.object(LabelDialog, 'pop_up', lambda *a, **k: self.answer))
        self.answer = 'cat'

    def patch(self, p):
        self.addCleanup(p.stop)
        return p.start()

    def path(self, *parts):
        return os.path.join(self.dir, *parts)

    def write(self, name, text, encoding='utf-8'):
        os.makedirs(os.path.dirname(self.path(name)), exist_ok=True)
        with open(self.path(name), 'w', encoding=encoding, newline='\n') as f:
            f.write(text)

    def read(self, name):
        with open(self.path(name), encoding='utf-8') as f:
            return f.read().replace('\r\n', '\n')

    def images(self, *names):
        for name in names:
            os.makedirs(os.path.dirname(self.path(name)), exist_ok=True)
            image = QImage(400, 200, QImage.Format_RGB32)
            image.fill(Qt.white)
            self.assertTrue(image.save(self.path(name)))

    def open(self, *args, classes='dog\nperson\ncat\n', fmt=None):
        list_file = os.path.join(tempfile.mkdtemp(), 'list.txt')
        self.addCleanup(shutil.rmtree, os.path.dirname(list_file), True)
        if classes is not None:
            with open(list_file, 'w', encoding='utf-8') as f:
                f.write(classes)
        args = args or (self.dir,)
        with mock.patch.object(labelImg.sys, 'argv', ['labelImg']):
            win = labelImg.MainWindow(args[0], list_file, *args[1:])
        self.win = win
        self.addCleanup(win.deleteLater)
        win.resize(900, 700)
        win.show()
        if fmt:
            win.set_format(fmt)
        self.events()
        win.set_clean()
        return win

    def events(self):
        for _ in range(5):
            app.processEvents()

    def draw(self, x1, y1, x2, y2):
        """Draws a box with the mouse, in pixels of the image."""
        canvas = self.win.canvas
        self.win.actions.create.trigger()

        def send(kind, x, y, button, buttons):
            p = (QPointF(x, y) + canvas.offset_to_center()) * canvas.scale
            app.sendEvent(canvas, QMouseEvent(kind, p, button, buttons, Qt.NoModifier))
        send(QEvent.MouseMove, x1, y1, Qt.NoButton, Qt.NoButton)
        send(QEvent.MouseButtonPress, x1, y1, Qt.LeftButton, Qt.LeftButton)
        send(QEvent.MouseMove, x2, y2, Qt.NoButton, Qt.LeftButton)
        self.events()
        send(QEvent.MouseButtonRelease, x2, y2, Qt.LeftButton, Qt.NoButton)
        self.events()

    def labels(self):
        items = [self.win.label_list.item(i).text() for i in range(self.win.label_list.count())]
        self.assertEqual(items, [s.label for s in self.win.canvas.shapes], 'the list and the picture differ')
        return items

    def ok(self):
        self.events()
        self.assertEqual([repr(e[1]) for e in self.errors], [])


class TestDrawing(WindowTest):

    def test_draw_save_and_open_again(self):
        self.images('a.png')
        win = self.open()
        self.draw(50.4, 40.4, 150.6, 120.6)
        self.assertEqual(self.labels(), ['cat'])
        win.save_file()
        self.ok()
        box = ElementTree.parse(self.path('a.xml')).find('object/bndbox')
        self.assertEqual([round(int(v.text) / 10) for v in box], [5, 4, 15, 12])
        win.load_file(self.path('a.png'))
        self.assertEqual(self.labels(), ['cat'])
        self.ok()

    def test_wheel_zoom_and_scroll(self):
        self.images('a.png')
        win = self.open()
        for delta in (120, -120, 30):
            win.zoom_request(delta)
            win.light_request(delta)
            win.scroll_request(delta, Qt.Vertical)
        win.set_fit_width(True)
        self.ok()

    def test_ctrl_does_not_turn_off_draw_squares(self):
        self.images('a.png')
        win = self.open()
        win.draw_squares_option.trigger()
        win.keyReleaseEvent(mock.Mock(key=lambda: Qt.Key_Control))
        self.assertTrue(win.canvas.draw_square)

    def test_duplicate(self):
        self.images('a.png')
        win = self.open()
        win.copy_selected_shape()  # nothing is selected
        self.draw(50, 40, 150, 120)
        win.save_file()
        win.canvas.select_shape(win.canvas.shapes[0])
        win.copy_selected_shape()
        self.assertEqual(self.labels(), ['cat', 'cat'])
        self.assertTrue(win.dirty, 'the copy would be lost without a question')
        self.ok()

    def test_default_label_without_a_class_list(self):
        self.images('a.png')
        win = self.open(classes=None)
        win.use_default_label_checkbox.setChecked(True)
        self.draw(50, 40, 150, 120)
        self.assertEqual(self.labels(), ['cat'])
        self.ok()

    def test_new_and_edited_labels_can_be_chosen_again(self):
        self.images('a.png')
        win = self.open()
        self.answer = 'bird'
        self.draw(50, 40, 150, 120)
        win.label_list.item(0).setSelected(True)
        self.answer = 'fish'
        win.edit_label()
        self.assertEqual(self.labels(), ['fish'])
        self.assertEqual(win.label_hist[-2:], ['bird', 'fish'])
        self.ok()


class TestYolo(WindowTest):

    def test_class_list_of_the_folder_is_kept(self):
        """The numbers in every other file of the folder depend on classes.txt."""
        self.images('a.png', 'b.png')
        self.write('classes.txt', 'car\nbus\n')
        self.write('a.txt', '1 0.500000 0.500000 0.200000 0.200000\n')
        self.write('b.txt', '0 0.500000 0.500000 0.200000 0.200000\n')
        win = self.open(fmt='YOLO')
        self.assertEqual(self.labels(), ['bus'])
        self.draw(10, 10, 60, 60)
        win.save_file()
        self.assertEqual(self.read('classes.txt'), 'car\nbus\ncat\n')
        self.assertEqual([line[0] for line in self.read('a.txt').splitlines()], ['1', '2'])
        win.open_next_image()
        self.assertEqual(self.labels(), ['car'])
        self.assertIn('bus', win.label_hist)
        self.ok()

    def test_class_list_is_kept_when_the_first_image_has_no_labels(self):
        self.images('a.png')
        self.write('classes.txt', 'car\nbus\n')
        win = self.open(fmt='YOLO')
        self.answer = 'bus'
        self.draw(10, 10, 60, 60)
        win.save_file()
        self.assertEqual(self.read('classes.txt'), 'car\nbus\n')
        self.assertEqual(self.read('a.txt')[0], '1')

    def test_new_folder_uses_the_predefined_classes(self):
        self.images('a.png')
        win = self.open(fmt='YOLO')
        self.draw(10, 10, 60, 60)
        win.save_file()
        self.assertEqual(self.read('classes.txt'), 'dog\nperson\ncat\n')
        self.assertEqual(self.read('a.txt')[0], '2')

    def test_opening_and_saving_changes_no_box(self):
        text = '0 0.501234 0.498765 0.123457 0.076543\n1 0.050000 0.050000 0.100000 0.100000\n'
        self.images('a.png')
        self.write('classes.txt', 'car\nbus\n')
        self.write('a.txt', text)
        win = self.open(fmt='YOLO')
        win.set_dirty()
        win.save_file()
        self.assertEqual(self.read('a.txt'), text)
        self.ok()

    def test_names_that_are_not_english(self):
        self.images('a.png')
        win = self.open(fmt='YOLO', classes='猫\nağaç\n')
        self.answer = 'ağaç'
        self.draw(10, 10, 60, 60)
        win.save_file()
        self.assertEqual(self.read('classes.txt'), '猫\nağaç\n')
        win.load_file(self.path('a.png'))
        self.assertEqual(self.labels(), ['ağaç'])
        self.ok()

    def test_blank_lines_and_two_spaces(self):
        self.images('a.png')
        self.write('classes.txt', 'car\nbus\n')
        self.write('a.txt', '\n1  0.5 0.5\t0.2 0.2\n\n0 0.5 0.5 0.1 0.1 0.93\n')
        self.open(fmt='YOLO')
        self.assertEqual(self.labels(), ['bus', 'car'])
        self.ok()

    def test_missing_class_list(self):
        self.images('a.png')
        self.write('a.txt', '1 0.5 0.5 0.2 0.2\n')
        self.open(fmt='YOLO')
        self.assertEqual(self.labels(), ['person'])
        self.ok()

    def test_labels_that_cannot_be_read_are_not_lost(self):
        for bad in ('9 0.5 0.5 0.2 0.2\n', '0 0.1 0.1 0.2 0.2 0.3 0.3 0.4 0.4\n', 'x\n'):
            with self.subTest(bad):
                self.images('a.png')
                self.write('classes.txt', 'car\n')
                self.write('a.txt', bad)
                self.critical.reset_mock()
                win = self.open(fmt='YOLO')
                self.critical.assert_called()
                self.draw(10, 10, 60, 60)
                win.save_file()
                self.assertEqual(self.read('a.txt.bak'), bad)
                self.assertEqual(len(self.read('a.txt').splitlines()), 1)
                os.remove(self.path('a.txt.bak'))
                self.ok()


class TestFolders(WindowTest):

    def test_clicking_another_image_asks_first(self):
        self.images('a.png', 'b.png')
        win = self.open()
        self.draw(10, 10, 60, 60)
        win.file_item_double_clicked(win.file_list_widget.item(1))
        self.warning.assert_called()
        self.assertEqual(self.labels(), ['cat'])
        self.warning.return_value = QMessageBox.Yes
        win.file_item_double_clicked(win.file_list_widget.item(1))
        self.assertTrue(os.path.exists(self.path('a.xml')))
        self.assertEqual(os.path.basename(win.file_path), 'b.png')
        self.ok()

    def test_auto_save(self):
        self.images('a.png', 'b.png')
        win = self.open()
        win.auto_saving.setChecked(True)
        self.draw(10, 10, 60, 60)
        win.open_next_image()
        self.warning.assert_not_called()
        self.assertTrue(os.path.exists(self.path('a.xml')))
        win.open_prev_image()
        self.assertEqual(self.labels(), ['cat'])
        self.ok()

    def test_same_name_in_two_folders(self):
        self.images('one/1.png', 'two/1.png', 'x.png')
        win = self.open()
        self.draw(10, 10, 60, 60)
        win.save_file()
        win.open_next_image()
        self.assertEqual(self.labels(), [])
        self.answer = 'dog'
        self.draw(10, 10, 60, 60)
        win.save_file()
        win.open_prev_image()
        self.assertEqual(self.labels(), ['cat'])
        self.ok()

    def test_a_broken_image_does_not_stop_the_way(self):
        self.images('a.png', 'c.png', 'd.png')
        self.write('b.png', 'not an image')
        win = self.open()
        win.open_next_image()
        self.critical.assert_called()
        win.set_fit_window(True)
        win.zoom_widget.setValue(50)
        self.events()
        win.open_next_image()
        self.assertEqual(os.path.basename(win.file_path or ''), 'c.png')
        win.open_prev_image()
        win.open_prev_image()
        self.assertEqual(os.path.basename(win.file_path or ''), 'a.png')
        self.ok()

    def test_folder_and_save_folder_as_arguments(self):
        self.images('in/a.png', 'other/z.png')
        os.makedirs(self.path('out'))
        self.write('out/a.txt', '1 0.5 0.5 0.2 0.2\n')
        self.write('out/classes.txt', 'car\nbus\n')
        settings = os.path.join(os.path.expanduser('~'), '.labelImgSettings.pkl')
        import pickle
        with open(settings, 'wb') as f:
            pickle.dump({'lastOpenDir': self.path('other')}, f)
        win = self.open(self.path('in'), self.path('out'))
        self.assertEqual(os.path.basename(win.file_path), 'a.png')
        self.assertEqual(self.labels(), ['bus'])
        self.assertEqual(win.default_save_dir, self.path('out'))
        self.ok()

    def test_chosen_save_folder_is_kept_and_cancel_changes_nothing(self):
        self.images('in/a.png')
        os.makedirs(self.path('out'))
        win = self.open(self.path('in'))
        with mock.patch.object(QFileDialog, 'getExistingDirectory', return_value=self.path('out')):
            win.change_save_dir_dialog()
        with mock.patch.object(QFileDialog, 'getExistingDirectory', return_value=''):
            win.open_dir_dialog()
        self.assertEqual(win.default_save_dir, self.path('out'))
        with mock.patch.object(QFileDialog, 'getExistingDirectory', return_value=self.path('in')):
            win.open_dir_dialog()
        self.assertEqual(win.default_save_dir, self.path('out'))
        self.ok()

    def test_change_save_folder_without_an_image(self):
        win = self.open()
        with mock.patch.object(QFileDialog, 'getExistingDirectory', return_value=self.dir):
            win.change_save_dir_dialog()
        win.save_file()
        win.verify_image()
        win.copy_previous_bounding_boxes()
        win.delete_image()
        self.ok()

    def test_changing_the_save_folder_keeps_unsaved_boxes(self):
        self.images('in/a.png')
        os.makedirs(self.path('out'))
        self.write('out/a.txt', '0 0.5 0.5 0.2 0.2\n')
        self.write('out/classes.txt', 'car\n')
        win = self.open(self.path('in'))
        self.draw(10, 10, 60, 60)
        with mock.patch.object(QFileDialog, 'getExistingDirectory', return_value=self.path('out')):
            win.change_save_dir_dialog()
        self.assertEqual(self.labels(), ['cat'])
        self.ok()

    def test_the_chosen_format_is_read_first(self):
        """With a.xml and a.txt, the boxes added in YOLO format looked lost after a restart."""
        self.images('a.png')
        win = self.open()
        self.draw(10, 10, 60, 60)
        win.save_file()
        win.change_format()
        self.draw(80, 80, 140, 140)
        win.save_file()
        win.load_file(self.path('a.png'))
        self.assertEqual(win.label_file_format, LabelFileFormat.YOLO)
        self.assertEqual(self.labels(), ['cat', 'cat'])
        self.ok()

    def test_copy_boxes_of_the_previous_image(self):
        self.images('a.png', 'b.png')
        win = self.open()
        self.draw(10, 10, 60, 60)
        win.save_file()
        win.open_next_image()
        self.answer = 'dog'
        self.draw(80, 80, 140, 140)
        win.copy_previous_bounding_boxes()
        self.assertEqual(self.labels(), ['dog', 'cat'])
        names = [n.text for n in ElementTree.parse(self.path('b.xml')).iter('name')]
        self.assertEqual(names, ['dog', 'cat'])
        self.ok()

    def test_delete_image_asks_and_goes_to_the_next(self):
        self.images('a.png', 'b.png', 'c.png')
        win = self.open()
        win.open_next_image()
        with mock.patch.object(QMessageBox, 'question', return_value=QMessageBox.No):
            win.delete_image()
        self.assertTrue(os.path.exists(self.path('b.png')))
        with mock.patch.object(QMessageBox, 'question', return_value=QMessageBox.Yes), \
                mock.patch.object(QFile, 'moveToTrash', lambda p: (os.remove(p), True)[1]):
            win.delete_image()
        self.assertFalse(os.path.exists(self.path('b.png')))
        self.assertEqual(os.path.basename(win.file_path), 'c.png')
        self.assertEqual(win.file_list_widget.count(), 2)
        self.assertEqual(win.counter_str(), '[2 / 2]')
        self.ok()

    def test_list_shows_which_images_have_labels(self):
        self.images('a.png', 'b.png')
        win = self.open()

        def marked():
            return [not win.file_list_widget.item(i).icon().isNull() for i in range(2)]
        self.assertEqual(marked(), [False, False])
        self.draw(10, 10, 60, 60)
        win.save_file()
        self.assertEqual(marked(), [True, False])
        self.ok()

    def test_open_a_label_file(self):
        self.images('a.png')
        win = self.open()
        self.draw(10, 10, 60, 60)
        win.save_file()
        win.load_file(self.path('a.xml'))
        self.assertEqual(os.path.basename(win.file_path), 'a.png')
        self.assertEqual(self.labels(), ['cat'])
        self.ok()

    def test_closing_can_be_cancelled(self):
        self.images('a.png')
        win = self.open()
        self.draw(10, 10, 60, 60)
        self.assertFalse(win.close())
        self.warning.return_value = QMessageBox.Yes
        self.assertTrue(win.close())
        self.assertTrue(os.path.exists(self.path('a.xml')))


class TestOtherFormats(WindowTest):

    def test_broken_xml_is_not_lost(self):
        self.images('a.png')
        self.write('a.xml', '<annotation><object>')
        win = self.open()
        self.critical.assert_called()
        self.draw(10, 10, 60, 60)
        win.save_file()
        self.assertEqual(self.read('a.xml.bak'), '<annotation><object>')
        self.ok()

    def test_xml_of_other_tools(self):
        self.images('a.png')
        self.write('a.xml', '<annotation><object><name>car</name><bndbox><xmin>10.5</xmin><ymin>10</ymin>'
                            '<xmax>60</xmax><ymax>60</ymax></bndbox></object></annotation>')
        self.open()
        self.assertEqual(self.labels(), ['car'])
        self.ok()

    def test_create_ml(self):
        self.images('a.png')
        win = self.open(fmt='CreateML')
        self.answer = '猫'
        self.draw(10, 10, 60, 60)
        win.save_file()
        self.assertEqual(json.loads(self.read('a.json'))[0]['annotations'][0]['label'], '猫')
        win.load_file(self.path('a.png'))
        self.assertEqual(self.labels(), ['猫'])
        self.assertFalse(win.canvas.shapes[0].difficult)
        self.ok()

    def test_a_folder_without_write_access_gives_a_message(self):
        self.images('a.png')
        win = self.open()
        self.draw(10, 10, 60, 60)
        win.default_save_dir = self.path('a.png')  # a file, so nothing can be saved in it
        win.save_file()
        self.critical.assert_called()
        self.assertTrue(win.dirty)
        self.ok()


class TestFiles(unittest.TestCase):

    def test_resources_are_up_to_date(self):
        """libs/resources.py is in the repository, so that nobody needs pyrcc5 to start the program."""
        for entry in ElementTree.parse(os.path.join(ROOT, 'resources.qrc')).iter('file'):
            f = QFile(':/' + entry.get('alias'))
            self.assertTrue(f.open(QFile.ReadOnly), entry.get('alias'))
            with open(os.path.join(ROOT, entry.text), 'rb') as source:
                self.assertEqual(bytes(f.readAll()).replace(b'\r\n', b'\n'),
                                 source.read().replace(b'\r\n', b'\n'), entry.text + ' changed. Run: make qt5py3')


if __name__ == '__main__':
    unittest.main()
