import { useEffect, useRef } from 'react';
import './chat.css';

function Chat({ chat, isTyping }) {
    const bottomRef = useRef(null);

    //Smooth scroll to the bottom for chat changes
    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [chat, isTyping]);

    return (
        <div className="chat">
            {chat.map((item, index) => (
                <div
                    key={index}
                    className={`message-container ${item.role.toLowerCase()}`}
                >
                    <div className="message-bubble">
                        <span className="sender-name">{item.role}</span>
                        <p>{item.message}</p>
                    </div>
                </div>
            ))}
            {/* Typing Indicator: Visible while the agent is processing/generating */}
            {isTyping && (
                <div className="message-container ai">
                    <div className="message-bubble typing-dots">
                        <span></span>
                        <span></span>
                        <span></span>
                    </div>
                </div>
            )}

            {/* Empty div acting as an anchor point for the auto-scroll functionality */}
            <div ref={bottomRef} />
        </div>
    );
}

export default Chat;