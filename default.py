import sys

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs
#from updateManager import manager

def _(id):
    return xbmcaddon.Addon().getLocalizedString(id)

def get_params():
    param_string = sys.argv[2][1:]
    if param_string:
        return dict(urllib.parse.parse_qsl(param_string))
    return {}

if __name__ == '__main__':
    # notify to service 
    xbmcaddon.Addon().setSetting('Exec', 'true')
