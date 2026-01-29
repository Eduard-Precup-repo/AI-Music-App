import React, { useState } from 'react';
import { Send, Paperclip } from 'lucide-react';
import './conversationBar.css'

const ConversationBar = ({ onSendMessage }) => {
    const [message, setMessage] = useState('');

    const handleSubmit = (e) => {
        e.preventDefault();
        if (message.trim()) {
            onSendMessage(message);
            setMessage('');
        }
    };

    return (
        <div className="chat-bar-container">
            <form onSubmit={handleSubmit} className="chat-bar-form">
                <button type="button" className="icon-btn">
                    <Paperclip size={20} />
                </button>

                <input
                    type="text"
                    placeholder="Describe your music idea..."
                    value={message}
                    onChange={(e) => setMessage(e.target.value)}
                    className="chat-input"
                />
                <button type="submit" className="send-btn" disabled={!message.trim()}>
                    <Send size={20} />
                </button>
            </form>
        </div>
    );
};

export default ConversationBar;