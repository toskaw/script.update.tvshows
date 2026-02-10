import simplejson as json
import sys
import time

import simplejson as json
import xbmc
import xbmcaddon
import xbmcgui

def sendJSON(method, json_params = {}):

    #This the generated JSON-RPC query code
    params = json.dumps({"jsonrpc":"2.0",
                         "method": method,
                         "params": json_params,
                         "id":0})

    #Response data is a binary string and I want to read it easily
    responseObject = xbmc.executeJSONRPC(params)
    return json.loads(responseObject).get("result")

class UpdateManager(xbmc.Monitor):

    def __init__(self, *args, **kwargs):
        xbmc.Monitor.__init__(self)
        self.list = []
        self.call = False
        self.call_time = 0
        self.path = ''
        self.dialog = None
        self.files = 0
        
    def onScanFinished(self, library):
        if library == 'video':
            xbmc.log('onScanFinished', xbmc.LOGDEBUG)
            xbmcaddon.Addon().setSetting('Exec', 'false')
            self.path = ''
            self.next()

    def onScanStarted(self, library):
        if library == 'video':
            xbmc.log('onScanStarted', xbmc.LOGDEBUG)
            self.call = False
            self.call_time = 0
            
    def onSettingsChanged(self):
        xbmc.log('onSetttingsChanged', xbmc.LOGDEBUG)
        if xbmcaddon.Addon().getSetting(id='Exec') == 'true':
            self.exec()

    def next(self, path = None):
        if self.dialog.iscanceled():
            # stop scan
            self.list.clear()
            self.dialog.close()
            self.call = False
            self.call_time = 0
            self.path = ''
            
        if self.list:
            if not path:
                path = self.list.pop(0)
            xbmc.log(f'Scan request {path}', xbmc.LOGDEBUG)
            ret = sendJSON('VideoLibrary.Scan', {'directory': path, 'showdialogs' : False})
            xbmc.log(f'sendJson replay:  {ret}', xbmc.LOGDEBUG)
            self.call = True
            self.call_time = time.time()
            self.path = path
            percent = 100 - len(self.list) * 100 / self.files
            self.dialog.update(int(percent), f'updating {path}')
        else:
            self.dialog.close()
            
    def exec(self):
        shows = self.get_video_list('library://video/tvshows/titles.xml')
        for show in shows:
            path = show['file']
            self.list.append(path)
        self.dialog = xbmcgui.DialogProgress()
        self.files = len(self.list)
        self.dialog.create('Update TVshows', 'scan new file')
        self.next()
        
    def get_video_list(self, path):
        method = "Files.GetDirectory"
        params = {"directory": path, "media":"video", "properties":[], "sort": {"method":"dateadded","order":"descending"}}
        res = sendJSON(method, params)
        return res['files']

    def check_blocked(self):
        if self.call:
            diff = time.time() - self.call_time
            if diff > 2.0:
                # retry scan request
                xbmc.log(f'retry scan path: {self.path} diff_time: {diff} sec', xbmc.LOGDEBUG)
                self.next(self.path)
manager = UpdateManager()

