import { useState, useEffect } from 'react';
import './userIcon.css';
import { UserRound, Music, Play, Trash2, Pencil } from 'lucide-react';
import api from '../../api/axios';

function UserIcon({ onLogout, onSelectSong, onDeleteSong }) {
    const [isOpen, setIsOpen] = useState(false);
    const [showFavorites, setShowFavorites] = useState(false);
    const [songs, setSongs] = useState([]);

    const fetchSongs = async () => {
        try {
            const response = await api.get('/songs/my-library');
            setSongs(response.data);
        } catch (error) {
            console.error("Error fetching library:", error);
        }
    };

    useEffect(() => {
        if (showFavorites) {
            fetchSongs();
        }
    }, [showFavorites]);

    const handleRename = async (id, currentName) => {
        const newName = prompt("Enter new name for the song:", currentName);
        if (newName && newName !== currentName) {
            try {
                await api.put(`/songs/${id}/name`, { newName: newName });
                fetchSongs();
            } catch (error) {
                console.error("Rename failed:", error);
                alert("Could not update the name.");
            }
        }
    };

    const handleDelete = async (id, fileUrl) => {
        if (window.confirm("Are you sure you want to delete this song?")) {
            try {
                await api.delete(`/songs/${id}`);
                onDeleteSong(fileUrl);
                fetchSongs();
            } catch (error) {
                console.error("Delete failed:", error);
                alert("Could not delete the song.");
            }
        }
    };

    return (
        <div className="user-menu-container">
            <div className="user-icon" onClick={() => setIsOpen(!isOpen)}>
                <UserRound className='icon' size={24} />
            </div>

            {isOpen && (
                <div className="dropdown-menu">
                    <div
                        className="menu-item"
                        onMouseEnter={() => setShowFavorites(true)}
                        onMouseLeave={() => setShowFavorites(false)}
                    >
                        <div className="menu-item-content">
                            <Music size={16} />
                            <span>Favorite Songs</span>
                        </div>

                        {showFavorites && (
                            <div className="favorites-side-panel">
                                <div className='favorites-content'>
                                    <h4>My Library</h4>
                                    <div className="songs-list">
                                        {songs.length === 0 ? (
                                            <p className="empty-msg">No saved songs</p>
                                        ) : (
                                            songs.map((song) => (
                                                <div key={song.id} className="song-item-container">
                                                    <div
                                                        className="song-info"
                                                        onClick={(e) => {
                                                            e.stopPropagation();
                                                            onSelectSong(song.fileUrl, song.name);
                                                        }}
                                                    >
                                                        <Play size={12} fill="currentColor" />
                                                        <span className="song-name" title={song.name}>
                                                            {song.name}
                                                        </span>
                                                    </div>

                                                    <div className="song-actions">
                                                        <button
                                                            className="action-btn rename"
                                                            onClick={(e) => {
                                                                e.stopPropagation();
                                                                handleRename(song.id, song.name);
                                                            }}
                                                            title="Rename"
                                                        >
                                                            <Pencil size={14} />
                                                        </button>
                                                        <button
                                                            className="action-btn delete"
                                                            onClick={(e) => {
                                                                e.stopPropagation();
                                                                handleDelete(song.id);
                                                            }}
                                                            title="Delete"
                                                        >
                                                            <Trash2 size={14} />
                                                        </button>
                                                    </div>
                                                </div>
                                            ))
                                        )}
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>
                    <button onClick={onLogout} className="logout-button">
                        Log Out
                    </button>
                </div>
            )}
        </div>
    );
}

export default UserIcon;