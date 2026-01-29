import ConversationBar from '../../Components/ConversationBar/conversationBar';
import NavBar from '../../Components/navigationBar/navBar';
import Chat from '../../Components/Chat/chat';
import './home.css';
import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../../context/AuthContext';
import api from '../../api/axios';
import { HeartPlus } from 'lucide-react';

function Home() {

    const { isLoggedIn } = useAuth();

    const [chatState, setChatState] = useState([])
    const [isTyping, setIsTyping] = useState(false);
    const [generatedMusic, setGeneratedMusic] = useState(null);
    const [currentSongTitle, setCurrentSongTitle] = useState("Latest Generation")
    const socketRef = useRef(null);

    useEffect(() => {
        if (!isLoggedIn) {
            // Reset all states to their initial values
            setChatState([]);
            setIsTyping(false);
            setGeneratedMusic(null);
            console.log(" [DEBUG] User logged out, clearing session data.");
        }
    }, [isLoggedIn]); // This runs every time isLoggedIn changes

    useEffect(() => {

        if (!isLoggedIn) {
            console.log(" [DEBUG] User not logged in. WebSocket connection skipped.");
            return;
        }
        // conection to fastAPI backend
        const socket = new WebSocket("ws://localhost:8000/ws/chat");
        socketRef.current = socket;

        socket.onopen = () => {
            console.log(" [DEBUG] WebSocket Connected ✅");
        };

        socket.onmessage = (e) => {
            const data = JSON.parse(e.data);
            setIsTyping(false);

            // If the message contains a URL, update the player state
            if (data.text.includes("URL: http")) {
                const url = data.text.split("URL: ")[1];
                setGeneratedMusic(url);
                setCurrentSongTitle("Latest Generation");
            }

            setChatState(prevState => [
                ...prevState,
                {
                    role: data.sender === "assistant" ? "AI" : "System",
                    message: data.text
                }
            ]);
        };

        socket.onerror = (err) => console.error(" [DEBUG] WebSocket Error:", err);
        socket.onclose = () => console.log(" [DEBUG] WebSocket Closed ❌");

        return () => {
            // Only close if it's actually open or connecting
            if (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING) {
                socket.close();
            }
        };
    }, [isLoggedIn]);

    const onSendMessage = (text) => {

        if (!isLoggedIn) {
            alert("Please log in first to use the AI generation features.");
            return;
        }

        if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
            socketRef.current.send(JSON.stringify({ text }));
            setChatState(prevState => [...prevState, { role: 'user', message: text }]);
            setIsTyping(true);
        } else {
            console.warn(" [DEBUG] Cannot send message: WebSocket is not open. Current state:", socketRef.current?.readyState);
        }
    };

    const handleSaveSong = async () => {
        if (!generatedMusic) return;

        const songName = prompt("What would you like to name this song?");
        if (!songName) return;

        try {
            // Using the 'api' instance which now has the Bearer token interceptor
            const response = await api.post('/songs/save', {
                name: songName,
                fileUrl: generatedMusic
            });

            if (response.status === 200) {
                alert("Song saved to your library!");
            }
        } catch (error) {
            console.error("Error saving song:", error.response);
            alert(error.response?.data || "Failed to save song. Make sure you are logged in.");
        }
    };

    const handleDeletedSongSync = (deletedUrl) => {
        // If the URL of the deleted song matches the one in the player, clear it
        if (generatedMusic === deletedUrl) {
            setGeneratedMusic(null);
            setCurrentSongTitle("Latest Generation");
            console.log(" [DEBUG] Currently playing song was deleted. Clearing player.");
        }
    };

    return (
        //<header>Home Page</header>
        <div className="main-container">
            <div>
                <NavBar onSelectSong={(url, name) => { setGeneratedMusic(url); setCurrentSongTitle(name); }} onDeleteSong={handleDeletedSongSync}></NavBar>
            </div>
            <div className='content-container'>
                <div className="title">ACE-Step</div>
                <div className={!isLoggedIn ? 'restricted-access' : ''}>
                    <ConversationBar
                        className='convbar'
                        onSendMessage={onSendMessage}
                    />
                    {!isLoggedIn && <p className="login-hint">Sign in to start generating music</p>}
                </div>
                <div>
                    <Chat chat={chatState} isTyping={isTyping} className='chatbar'></Chat>
                </div>

                {generatedMusic && (
                    <div className="audio-player-zone">
                        <p>Playing: {currentSongTitle}</p>
                        <div className="player-controls-container">
                            <audio controls src={generatedMusic} key={generatedMusic}>
                                Your browser does not support the audio element.
                            </audio>
                            {isLoggedIn && ( // currentSongTitle === "Latest Generation" &&
                                <button
                                    className="heart-button"
                                    onClick={handleSaveSong}
                                    title="Save to Library"
                                >
                                    <HeartPlus />
                                </button>
                            )}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

export default Home;
