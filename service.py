import xbmc
import xbmcgui


class NowPlayingMonitor(xbmc.Monitor):

    def __init__(self):
        super(NowPlayingMonitor, self).__init__()


class UpdateNowPlaying(xbmc.Player):
    def __init__(self):
        super().__init__()
        self.LOGTITLE = '[ASM Override]'
        self.MONITOR = NowPlayingMonitor()
        self._log('Starting...')

    def onAVStarted(self):
        is_pvr_radio = False
        playing_file = self.getPlayingFile()
        if self.isPlayingAudio() and playing_file.startswith("pvr://"):
            is_pvr_radio = True
            self._log('this is probably a PVR radio station')
            self._log('Trying to update now playing information for %s' %
                      playing_file)
            while playing_file.startswith("pvr://"):
                if self._get_infolabel('RadioMonitor.Playing') == 'true':
                    item = xbmcgui.ListItem()
                    item.setPath(playing_file)
                    artist = self._get_current_artist()
                    if artist:
                        title = self._get_infolabel('RadioMonitor.Title')
                        genre = self._get_infolabel('RadioMonitor.Genre')
                        album = self._get_infolabel('RadioMonitor.Album')
                        year = self._get_infolabel('RadioMonitor.FirstRelease')
                        logo = self._get_infolabel('RadioMonitor.Logo')
                        item.setInfo('music', {
                                     'title': title, 'artist': artist, 'genre': genre, 'album': album, 'year': year})
                        self.updateInfoTag(item)
                        self._log(
                            'Updating now playing information with %s' % artist)
                if self.MONITOR.waitForAbort(1):
                    break
        if not is_pvr_radio:
            self._log('this is not a PVR radio station %s' % playing_file)
        else:
            self._log('playback apparently stopped...')

    def _get_infolabel(self, item, windowid='Home'):
        if item:
            try:
                infolabel = xbmc.getInfoLabel(
                    'Window(%s).Property(%s)' % (windowid, item)).strip()
            except:
                infolabel = ''
        else:
            infolabel = ''
        return infolabel

    def _get_current_artist(self):
        c = 1
        artist = ''
        while not artist and c <= 5:
            artist = self._get_infolabel('RadioMonitor.Artist').strip()
            if not artist:
                self._log(
                    'ASM active but no new artist yet, waiting for metadata loop %s' % str(c))
                c += 1
                if self.MONITOR.waitForAbort(5):
                    return ('')

    def _log(self, message):
        xbmc.log('%s %s' % (self.LOGTITLE, message), xbmc.LOGDEBUG)


if __name__ == '__main__':
    monitor = NowPlayingMonitor()
    nowplaying = UpdateNowPlaying()
    while not monitor.abortRequested():
        if monitor.waitForAbort(1):
            break
