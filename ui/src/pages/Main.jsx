import React, { useState, useRef, useEffect } from 'react';
import logo from '../assets/img/codewild_logo.png';
export default function MainPage() {
    const [messages, setMessages] = useState([
        { id: 1, role: 'assistant', content: 'Hello! I am CodeWildChat. Can i help you?' }
    ]);
    const [input, setInput] = useState('');
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(scrollToBottom, [messages]);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const userMessage = { id: Date.now(), role: 'user', content: input };
        setMessages(prev => [...prev, userMessage]);
        setInput('');

        setTimeout(() => {
            const botResponse = {
                id: Date.now() + 1,
                role: 'assistant',
                content: getBotResponse(input)
            };
            setMessages(prev => [...prev, botResponse]);
        }, 1000);
    };

    const getBotResponse = async (question) => {
        try {
            const response = await fetch("http://localhost:8000/api/v1/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ query: question })
            });

            const data = await response.json();

            if (response.status === 200) {
                return data['data'];
            } else {
                return `Ошибка: ${data.message || "Не удалось получить ответ"}`;
            }
        } catch (error) {
            return `Ошибка соединения: ${error.message}`;
        }
    };


    return (
        <div className="chat-container">
            <header className="chat-header">
                <table>
                    <tr>
                        <td> <img src={logo} alt="" className={"logo_img"}/></td>
                        <td className={"td_style"}><span className={"logo_title"}>CodeWild</span><span className={"logo_chat"}>Chat</span>
                                    <br/>
                                Чат CodeWild для получения информации по данным от Autoria
                        </td>
                    </tr>
                </table>

            </header>

            <div className="messages-container">
                {messages.map(msg => (
                    <div key={msg.id} className={`message ${msg.role}`}>
                        <div className="avatar">
                            {msg.role === 'assistant' ? '🤖' : '👤'}
                        </div>
                        <div className="message-content">
                            {msg.content}
                        </div>
                    </div>
                ))}
                <div ref={messagesEndRef} />
            </div>

            <form className="input-container" onSubmit={handleSubmit}>
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Введите сообщение..."
                />
                <button type="submit">Отправить</button>
            </form>
        </div>
    );
}
