class PlaylistIterator:
    """
    A custom music playlist iterator that allows navigation through songs
    with next/previous functionality and looping behavior.
    """
    
    def __init__(self, songs, loop=True, shuffle=False):
        """
        Initialize the playlist iterator
        
        Args:
            songs: List of song titles or song objects
            loop: Whether to loop back to start when reaching the end
            shuffle: Whether to shuffle the playlist
        """
        if not songs:
            raise ValueError("Playlist cannot be empty")
        
        self.songs = songs.copy()
        self.loop = loop
        self.shuffle = shuffle
        self.current_index = 0
        self.play_count = {i: 0 for i in range(len(songs))}
        self.history = []
        
        if shuffle:
            self._shuffle_playlist()
    
    def _shuffle_playlist(self):
        """Shuffle the playlist while preserving current song if playing"""
        if self.current_index < len(self.songs):
            current_song = self.songs[self.current_index]
            import random
            random.shuffle(self.songs)
            # Try to find the current song in shuffled list and set index
            try:
                self.current_index = self.songs.index(current_song)
            except ValueError:
                self.current_index = 0
        else:
            import random
            random.shuffle(self.songs)
            self.current_index = 0
    
    def __iter__(self):
        """Return the iterator object"""
        return self
    
    def __next__(self):
        """Get the next song in the playlist"""
        if not self.songs:
            raise StopIteration("Playlist is empty")
        
        # If we're at the end and not looping, stop iteration
        if self.current_index >= len(self.songs) and not self.loop:
            raise StopIteration("End of playlist reached")
        
        # Handle looping behavior
        if self.current_index >= len(self.songs):
            self.current_index = 0
        
        song = self.songs[self.current_index]
        self.play_count[self.current_index] += 1
        self.history.append(self.current_index)
        
        # Move to next position for subsequent call
        self.current_index += 1
        
        return song
    
    def next_song(self):
        """Explicitly get the next song (alternative to next())"""
        try:
            return self.__next__()
        except StopIteration as e:
            return str(e)
    
    def previous_song(self):
        """Go back to the previous song"""
        if not self.songs:
            return "Playlist is empty"
        
        if not self.history:
            return "No previous songs in history"
        
        # Remove current position from history
        if self.history and self.history[-1] == self.current_index - 1:
            self.history.pop()
        
        # Get the previous song from history
        if self.history:
            prev_index = self.history.pop()
            self.current_index = prev_index
            song = self.songs[prev_index]
            self.play_count[prev_index] += 1
            return song
        else:
            # If no history, go to the last song with looping
            if self.loop:
                self.current_index = len(self.songs) - 1
                song = self.songs[self.current_index]
                self.play_count[self.current_index] += 1
                self.current_index += 1  # Prepare for next call
                return song
            else:
                return "Already at the beginning of playlist"
    
    def current_song(self):
        """Get the current song without advancing"""
        if not self.songs or self.current_index == 0:
            return "No song currently playing"
        
        # Since __next__ advances, current is actually the one we're about to play
        current_idx = self.current_index - 1 if self.current_index > 0 else len(self.songs) - 1
        return self.songs[current_idx]
    
    def reset(self):
        """Reset the playlist to the beginning"""
        self.current_index = 0
        self.history.clear()
        return "Playlist reset to start"
    
    def add_song(self, song, position=None):
        """Add a song to the playlist"""
        if position is None:
            self.songs.append(song)
            # Initialize play count for new song
            new_index = len(self.songs) - 1
            self.play_count[new_index] = 0
        else:
            if position < 0 or position > len(self.songs):
                raise ValueError("Invalid position")
            self.songs.insert(position, song)
            # Update play counts for shifted songs
            self.play_count = {i: self.play_count.get(i, 0) for i in range(len(self.songs))}
        
        return f"Added '{song}' to playlist"
    
    def remove_song(self, song_or_index):
        """Remove a song from the playlist"""
        if isinstance(song_or_index, int):
            if song_or_index < 0 or song_or_index >= len(self.songs):
                raise ValueError("Invalid index")
            removed_song = self.songs.pop(song_or_index)
            # Update play counts
            self.play_count = {i: self.play_count.get(i + 1, 0) for i in range(len(self.songs))}
        else:
            if song_or_index not in self.songs:
                raise ValueError("Song not found in playlist")
            index = self.songs.index(song_or_index)
            removed_song = self.songs.pop(index)
            # Update play counts
            self.play_count = {i: self.play_count.get(i + (1 if i >= index else 0), 0) 
                             for i in range(len(self.songs))}
        
        # Adjust current index if needed
        if self.current_index >= len(self.songs):
            self.current_index = max(0, len(self.songs) - 1)
        
        return f"Removed '{removed_song}' from playlist"
    
    def shuffle_playlist(self):
        """Shuffle the current playlist"""
        self._shuffle_playlist()
        return "Playlist shuffled"
    
    def get_playlist_info(self):
        """Get information about the current playlist state"""
        total_songs = len(self.songs)
        current_pos = self.current_index if self.current_index < total_songs else 0
        
        # Calculate most played songs
        most_played = sorted(self.play_count.items(), key=lambda x: x[1], reverse=True)[:3]
        most_played_songs = [(self.songs[idx], count) for idx, count in most_played]
        
        return {
            'total_songs': total_songs,
            'current_position': current_pos,
            'current_song': self.songs[current_pos] if total_songs > 0 else None,
            'loop_enabled': self.loop,
            'shuffle_enabled': self.shuffle,
            'most_played': most_played_songs,
            'history_length': len(self.history)
        }
    
    def jump_to_song(self, song_or_index):
        """Jump to a specific song in the playlist"""
        if isinstance(song_or_index, int):
            if song_or_index < 0 or song_or_index >= len(self.songs):
                raise ValueError("Invalid index")
            self.current_index = song_or_index
            song = self.songs[song_or_index]
        else:
            if song_or_index not in self.songs:
                raise ValueError("Song not found in playlist")
            self.current_index = self.songs.index(song_or_index)
            song = song_or_index
        
        self.history.append(self.current_index)
        return f"Jumped to '{song}'"
    
    def __len__(self):
        """Return the number of songs in the playlist"""
        return len(self.songs)
    
    def __str__(self):
        """String representation of the playlist"""
        info = self.get_playlist_info()
        songs_list = "\n".join([f"  {i+1}. {song}" for i, song in enumerate(self.songs)])
        return f"Playlist ({len(self.songs)} songs):\n{songs_list}"


# Advanced playlist manager with multiple playlists
class PlaylistManager:
    """Manager for multiple playlists"""
    
    def __init__(self):
        self.playlists = {}
        self.current_playlist = None
    
    def create_playlist(self, name, songs, loop=True, shuffle=False):
        """Create a new playlist"""
        if name in self.playlists:
            raise ValueError(f"Playlist '{name}' already exists")
        
        self.playlists[name] = PlaylistIterator(songs, loop, shuffle)
        if self.current_playlist is None:
            self.current_playlist = name
        return f"Created playlist '{name}' with {len(songs)} songs"
    
    def switch_playlist(self, name):
        """Switch to a different playlist"""
        if name not in self.playlists:
            raise ValueError(f"Playlist '{name}' not found")
        
        self.current_playlist = name
        return f"Switched to playlist '{name}'"
    
    def get_current_playlist(self):
        """Get the current active playlist"""
        if self.current_playlist is None:
            return None
        return self.playlists[self.current_playlist]
    
    def list_playlists(self):
        """List all available playlists"""
        return list(self.playlists.keys())


# Demonstration functions
def demo_basic_functionality():
    """Demonstrate basic playlist iterator functionality"""
    print("=== BASIC PLAYLIST FUNCTIONALITY ===")
    
    # Create a playlist
    songs = [
        "Bohemian Rhapsody - Queen",
        "Hotel California - Eagles",
        "Sweet Child O' Mine - Guns N' Roses",
        "Smells Like Teen Spirit - Nirvana",
        "Billie Jean - Michael Jackson"
    ]
    
    playlist = PlaylistIterator(songs, loop=True)
    
    print("Initial playlist:")
    print(playlist)
    print()
    
    # Play through some songs
    print("1. Playing first 3 songs:")
    for i in range(3):
        song = next(playlist)
        print(f"   ▶️ Now playing: {song}")
    
    print(f"\n2. Current song: {playlist.current_song()}")
    
    print("\n3. Going back to previous song:")
    prev_song = playlist.previous_song()
    print(f"   ◀️ Now playing: {prev_song}")
    
    print("\n4. Playing next song:")
    next_song = playlist.next_song()
    print(f"   ▶️ Now playing: {next_song}")


def demo_advanced_features():
    """Demonstrate advanced playlist features"""
    print("\n=== ADVANCED FEATURES ===")
    
    songs = [
        "Shape of You - Ed Sheeran",
        "Blinding Lights - The Weeknd",
        "Dance Monkey - Tones and I",
        "Bad Guy - Billie Eilish",
        "Watermelon Sugar - Harry Styles"
    ]
    
    playlist = PlaylistIterator(songs, loop=True)
    
    print("1. Playlist information:")
    info = playlist.get_playlist_info()
    print(f"   Total songs: {info['total_songs']}")
    print(f"   Loop enabled: {info['loop_enabled']}")
    print(f"   Current song: {info['current_song']}")
    
    print("\n2. Adding and removing songs:")
    print(f"   {playlist.add_song('Levitating - Dua Lipa')}")
    print(f"   {playlist.remove_song('Dance Monkey - Tones and I')}")
    
    print("\n3. Playing all songs to demonstrate looping:")
    for i in range(len(playlist) + 2):  # Play more than total to show looping
        song = playlist.next_song()
        print(f"   {i+1}. {song}")
    
    print("\n4. Jumping to specific song:")
    print(f"   {playlist.jump_to_song(2)}")
    print(f"   Current: {playlist.current_song()}")


def demo_playlist_manager():
    """Demonstrate playlist manager with multiple playlists"""
    print("\n=== PLAYLIST MANAGER ===")
    
    manager = PlaylistManager()
    
    # Create different playlists
    rock_songs = [
        "Back in Black - AC/DC",
        "Livin' on a Prayer - Bon Jovi",
        "Sweet Home Alabama - Lynyrd Skynyrd"
    ]
    
    pop_songs = [
        "Uptown Funk - Mark Ronson ft. Bruno Mars",
        "Shake It Off - Taylor Swift",
        "Happy - Pharrell Williams"
    ]
    
    print(manager.create_playlist("Rock Classics", rock_songs))
    print(manager.create_playlist("Pop Hits", pop_songs, shuffle=True))
    
    print(f"\nAvailable playlists: {manager.list_playlists()}")
    
    # Demonstrate switching between playlists
    current = manager.get_current_playlist()
    print(f"\nCurrent playlist: Rock Classics")
    print(f"First song: {current.next_song()}")
    
    print(manager.switch_playlist("Pop Hits"))
    current = manager.get_current_playlist()
    print(f"First song in Pop Hits: {current.next_song()}")


def demo_interactive_player():
    """Interactive playlist demonstration"""
    print("\n=== INTERACTIVE PLAYLIST PLAYER ===")
    
    # Sample playlists
    sample_songs = [
        "Imagine - John Lennon",
        "What a Wonderful World - Louis Armstrong",
        "Hallelujah - Leonard Cohen",
        "Yesterday - The Beatles",
        "Let It Be - The Beatles",
        "Bridge Over Troubled Water - Simon & Garfunkel"
    ]
    
    playlist = PlaylistIterator(sample_songs, loop=True)
    
    commands = {
        'n': 'Next song',
        'p': 'Previous song',
        'c': 'Current song',
        'i': 'Playlist info',
        'j': 'Jump to song',
        'a': 'Add song',
        'r': 'Remove song',
        's': 'Shuffle',
        'l': 'Toggle loop',
        'q': 'Quit'
    }
    
    print("Interactive Playlist Player")
    print("Commands:")
    for key, desc in commands.items():
        print(f"  {key} - {desc}")
    
    while True:
        print(f"\n{'='*50}")
        command = input("Enter command: ").strip().lower()
        
        if command == 'q':
            print("Thanks for using the playlist player!")
            break
        
        elif command == 'n':
            song = playlist.next_song()
            print(f"🎵 Now playing: {song}")
        
        elif command == 'p':
            song = playlist.previous_song()
            print(f"🎵 Now playing: {song}")
        
        elif command == 'c':
            current = playlist.current_song()
            print(f"🎵 Current song: {current}")
        
        elif command == 'i':
            info = playlist.get_playlist_info()
            print(f"📊 Playlist Info:")
            print(f"   Total songs: {info['total_songs']}")
            print(f"   Current: {info['current_song']}")
            print(f"   Loop: {'On' if info['loop_enabled'] else 'Off'}")
            if info['most_played']:
                print("   Most played:")
                for song, count in info['most_played']:
                    print(f"     - {song} ({count} plays)")
        
        elif command == 'j':
            try:
                print("Available songs:")
                for i, song in enumerate(playlist.songs):
                    print(f"  {i}: {song}")
                choice = input("Enter song number or name: ").strip()
                if choice.isdigit():
                    result = playlist.jump_to_song(int(choice))
                else:
                    result = playlist.jump_to_song(choice)
                print(result)
            except (ValueError, IndexError) as e:
                print(f"Error: {e}")
        
        elif command == 'a':
            new_song = input("Enter song name to add: ").strip()
            if new_song:
                print(playlist.add_song(new_song))
        
        elif command == 'r':
            try:
                print("Available songs:")
                for i, song in enumerate(playlist.songs):
                    print(f"  {i}: {song}")
                choice = input("Enter song number or name to remove: ").strip()
                if choice.isdigit():
                    result = playlist.remove_song(int(choice))
                else:
                    result = playlist.remove_song(choice)
                print(result)
            except (ValueError, IndexError) as e:
                print(f"Error: {e}")
        
        elif command == 's':
            print(playlist.shuffle_playlist())
            print("Shuffled playlist:")
            for i, song in enumerate(playlist.songs):
                print(f"  {i}: {song}")
        
        elif command == 'l':
            playlist.loop = not playlist.loop
            status = "enabled" if playlist.loop else "disabled"
            print(f"Looping {status}")
        
        else:
            print("Invalid command. Available commands:")
            for key, desc in commands.items():
                print(f"  {key} - {desc}")


if __name__ == "__main__":
    # Run all demonstrations
    demo_basic_functionality()
    demo_advanced_features()
    demo_playlist_manager()
    
    # Uncomment to try interactive mode
    # demo_interactive_player()