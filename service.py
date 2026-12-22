import xbmc
import xbmcgui
import requests
import json
from datetime import datetime, timezone, timedelta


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
        station = self.getPlayingItem().getLabel()
        self._log('AV started for station: %s' % station)
        if station != 'Q99':
            self._log('Not Q99, ignoring...')
            return
        self.MONITOR.waitForAbort(2)
        playing_file = self.getPlayingFile()
        if self.isPlayingAudio():
            self._log('Trying to update now playing information for %s' %
                      playing_file)
            while self.isPlayingAudio():
                self._log('Polling for now playing information...')
                try:
                    item = xbmcgui.ListItem()
                    tag = item.getMusicInfoTag()
                except RuntimeError as e:
                    self._log('Error getting music info tag: %s' % str(e))
                    break
                artist, title = self._poll_for_info()
                if artist:
                    tag.setTitle(title)
                    tag.setArtist(artist)
                    tag.setAlbum(station)
                else:
                    tag.setTitle(station)
                    tag.setArtist('')
                try:
                    self.updateInfoTag(item)
                except RuntimeError as e:
                    self._log('Error updating info tag: %s' % str(e))
                    break
                self._log(
                    'Updating now playing information with %s and %s' % (artist, title))
                if self.MONITOR.waitForAbort(30):
                    break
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

    def _poll_for_info(self):
        url = "https://api-nowplaying.amperwave.net/api/v1/prtplus/nowplaying/16/1296/nowplaying.js?widget=nowrecentcombined"
        response = requests.get(url)
        text = response.text
        # Strip the callback function prefix and the trailing parenthesis/semicolon
        json_str = text[text.find("(") + 1: text.rfind(")")]
        # Parse the cleaned JSON string
        data = json.loads(json_str)
        first_item = data["performances"][0]
        artist = first_item["artist"]
        title = first_item["title"]
        timestamp = first_item["time"]
        song_time = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        age = datetime.now(timezone.utc) - song_time
        self._log('Fetched now playing info: %s - %s (age: %s)' %
                  (artist, title, age))
        if age < timedelta(minutes=5):
            # Timestamp is fresh
            return artist, title
        else:
            # Timestamp is too old
            return '', ''

    def _log(self, message):
        xbmc.log('%s %s' % (self.LOGTITLE, message), xbmc.LOGDEBUG)


if __name__ == '__main__':
    monitor = NowPlayingMonitor()
    nowplaying = UpdateNowPlaying()
    while not monitor.abortRequested():
        if monitor.waitForAbort(1):
            break
