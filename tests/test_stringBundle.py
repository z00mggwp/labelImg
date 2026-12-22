import os
import sys
import unittest
from unittest import mock

import libs.resources
from libs.stringBundle import StringBundle

class TestStringBundle(unittest.TestCase):

    def test_loadDefaultBundle_withoutError(self):
        str_bundle = StringBundle.get_bundle('en')
        self.assertEqual(str_bundle.get_string("openDir"), 'Open Dir', 'Fail to load the default bundle')

    def test_fallback_withoutError(self):
        str_bundle = StringBundle.get_bundle('zh-TW')
        self.assertEqual(str_bundle.get_string("openDir"), u'\u958B\u555F\u76EE\u9304', 'Fail to load the zh-TW bundle')

    def test_setInvaleLocaleToEnv_printErrorMsg(self):
        with mock.patch.dict(os.environ, LC_ALL='UTF-8', LANG='UTF-8'):
            str_bundle = StringBundle.get_bundle()
        self.assertIn('openDir', str_bundle.id_to_message)


if __name__ == '__main__':
    unittest.main()
