#!/usr/bin/env python
# -*- coding: utf8 -*-
import os

from libs.constants import DEFAULT_ENCODING
from libs.files import read_text, write_text

TXT_EXT = '.txt'
ENCODE_METHOD = DEFAULT_ENCODING


def read_classes(path):
    """The names in a classes.txt. The line number is the number in the label files."""
    if not os.path.isfile(path):
        return []
    text = read_text(path).rstrip()
    return [name.strip() for name in text.split('\n')] if text else []


class YOLOWriter:

    def __init__(self, folder_name, filename, img_size, database_src='Unknown', local_img_path=None):
        self.folder_name = folder_name
        self.filename = filename
        self.database_src = database_src
        self.img_size = img_size
        self.box_list = []
        self.local_img_path = local_img_path
        self.verified = False

    def add_bnd_box(self, x_min, y_min, x_max, y_max, name, difficult):
        bnd_box = {'xmin': x_min, 'ymin': y_min, 'xmax': x_max, 'ymax': y_max}
        bnd_box['name'] = name
        bnd_box['difficult'] = difficult
        self.box_list.append(bnd_box)

    def bnd_box_to_yolo_line(self, box, class_list):
        x_min = box['xmin']
        x_max = box['xmax']
        y_min = box['ymin']
        y_max = box['ymax']

        x_center = float((x_min + x_max)) / 2 / self.img_size[1]
        y_center = float((y_min + y_max)) / 2 / self.img_size[0]

        w = float((x_max - x_min)) / self.img_size[1]
        h = float((y_max - y_min)) / self.img_size[0]

        # PR387
        box_name = box['name']
        if box_name not in class_list:
            class_list.append(box_name)

        class_index = class_list.index(box_name)

        return class_index, x_center, y_center, w, h

    def save(self, class_list=(), target_file=None):
        """Writes the boxes, and classes.txt next to them.

        The classes.txt that is in the folder wins over class_list, because all
        other files in that folder use its numbers. New names go to the end.
        """
        if target_file is None:
            target_file = self.filename + TXT_EXT
        classes_file = os.path.join(os.path.dirname(os.path.abspath(target_file)), "classes.txt")
        old_classes = read_classes(classes_file)
        classes = list(old_classes or class_list)

        lines = ["%d %.6f %.6f %.6f %.6f\n" % self.bnd_box_to_yolo_line(box, classes) for box in self.box_list]

        if classes != old_classes:
            write_text(classes_file, ''.join(c + '\n' for c in classes))
        write_text(target_file, ''.join(lines))


class YoloReader:

    def __init__(self, file_path, image, class_list_path=None, default_classes=()):
        # shapes type:
        # [labbel, [(x1,y1), (x2,y2), (x3,y3), (x4,y4)], color, color, difficult]
        self.shapes = []
        self.file_path = file_path

        if class_list_path is None:
            dir_path = os.path.dirname(os.path.realpath(self.file_path))
            class_list_path = os.path.join(dir_path, "classes.txt")
        self.class_list_path = class_list_path
        self.classes = read_classes(class_list_path) or list(default_classes)

        self.img_size = [image.height(), image.width(),
                         1 if image.isGrayscale() else 3]

        self.verified = False
        self.parse_yolo_format()

    def get_shapes(self):
        return self.shapes

    def add_shape(self, label, x_min, y_min, x_max, y_max, difficult):

        points = [(x_min, y_min), (x_max, y_min), (x_max, y_max), (x_min, y_max)]
        self.shapes.append((label, points, None, None, difficult))

    def yolo_line_to_shape(self, class_index, x_center, y_center, w, h):
        index = int(float(class_index))
        if not 0 <= index < len(self.classes):
            raise ValueError('class number %d is not in %s' % (index, self.class_list_path))

        x_center, y_center, w, h = float(x_center), float(y_center), float(w), float(h)
        # Not rounded to whole pixels, so that opening and saving changes nothing
        x_min = self.img_size[1] * max(x_center - w / 2, 0)
        x_max = self.img_size[1] * min(x_center + w / 2, 1)
        y_min = self.img_size[0] * max(y_center - h / 2, 0)
        y_max = self.img_size[0] * min(y_center + h / 2, 1)

        return self.classes[index], x_min, y_min, x_max, y_max

    def parse_yolo_format(self):
        for number, line in enumerate(read_text(self.file_path).split('\n'), 1):
            values = line.split()
            if not values:
                continue
            # Detectors write the confidence as a sixth value
            if len(values) not in (5, 6):
                raise ValueError('line %d has %d values. A box has 5: class, x, y, width, height'
                                 % (number, len(values)))
            label, x_min, y_min, x_max, y_max = self.yolo_line_to_shape(*values[:5])

            # Caveat: difficult flag is discarded when saved as yolo format.
            self.add_shape(label, x_min, y_min, x_max, y_max, False)
