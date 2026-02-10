import xbmc
import xbmcaddon
from updateManager import manager

if __name__ == '__main__':
    xbmcaddon.Addon().setSetting('Exec', 'false')
    if xbmcaddon.Addon('script.update.tvshows').getSetting(id='AutoUpdate') == 'true':
        manager.exec()

    xbmc.log('Start', xbmc.LOGDEBUG)
    while not manager.abortRequested():
        # Sleep/wait for abort for 10 seconds
        if manager.waitForAbort(10):
            # Abort was requested while waiting. We should exit
            break
        # scan sometimes stop 
        manager.check_blocked()
    xbmc.log('Exit', xbmc.LOGDEBUG)

