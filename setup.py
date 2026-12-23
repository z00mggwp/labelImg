#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys

from setuptools import find_packages, setup

here = os.path.abspath(os.path.dirname(__file__))
about = {}


def read(name):
    with open(os.path.join(here, name), encoding='utf-8') as f:
        return f.read()


exec(read(os.path.join('libs', '__init__.py')), about)

# Only for "python setup.py py2app", which makes a macOS app
app_options = {}
if 'py2app' in sys.argv:
    app_options = dict(
        app=['labelImg.py'],
        options={'py2app': {'argv_emulation': True, 'iconfile': 'resources/icons/app.icns'}},
        setup_requires=['py2app'],
    )

setup(
    name='labelImg',
    version=about['__version__'],
    description="LabelImg is a graphical image annotation tool and label object bounding boxes in images",
    long_description=read('README.rst') + '\n\n' + read('HISTORY.rst'),
    long_description_content_type='text/x-rst',
    author="TzuTa Lin",
    author_email='tzu.ta.lin@gmail.com',
    url='https://github.com/z00mggwp/labelImg',
    python_requires='>=3.8',
    package_dir={'labelImg': '.'},
    packages=find_packages(include=['libs']) + ['labelImg'],
    package_data={'labelImg': ['data/predefined_classes.txt']},
    entry_points={'console_scripts': ['labelImg=labelImg.labelImg:main']},
    install_requires=['pyqt5>=5.15,!=5.15.12', 'lxml'],
    license="MIT",
    zip_safe=False,
    keywords='labelImg labelTool development annotation deeplearning',
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Intended Audience :: Developers',
        'Natural Language :: English',
        'Programming Language :: Python :: 3',
    ],
    **app_options
)
