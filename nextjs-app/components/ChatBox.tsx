'use client';

import React, { useState, useRef, useEffect } from 'react';
import Message from './Message';

interface ChatMessage {
    role: 'user' | 'assistant';
    content: string;
}

interface ChatBoxProps {
    onSendMessage: (message: string) => Promise<void>;
    messages: ChatMessage[];
    isLoading: boolean;
}

const ChatBox: React.FC<ChatBoxProps> = ({ onSendMessage, messages, isLoading }) => {
    const [input, setInput] = useState('');
    const messagesEndRef = useRef<HTMLDivElement>(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, isLoading]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!input.trim() || isLoading) return;

        const message = input.trim();
        setInput('');
        await onSendMessage(message);
    };

    return (
        <div className="flex flex-col h-full glass rounded-3xl shadow-2xl overflow-hidden border border-white/30">
            {/* Header */}
            <div className="bg-white/40 backdrop-blur-xl border-b border-white/20 px-8 py-5 flex justify-between items-center">
                <div>
                    <h2 className="text-xl font-bold text-gray-900 tracking-tight">Task Assistant</h2>
                    <div className="flex items-center mt-1">
                        <span className="relative flex h-2 w-2 mr-2">
                            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                            <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
                        </span>
                        <p className="text-[10px] text-green-700 font-bold uppercase tracking-widest">
                            AI Agent Online
                        </p>
                    </div>
                </div>
                <div className="flex space-x-2">
                    <div className="w-3 h-3 rounded-full bg-red-400/50"></div>
                    <div className="w-3 h-3 rounded-full bg-yellow-400/50"></div>
                    <div className="w-3 h-3 rounded-full bg-green-400/50"></div>
                </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto px-6 py-8 space-y-4 custom-scrollbar bg-gradient-to-b from-white/10 to-transparent">
                {messages.length === 0 ? (
                    <div className="h-full flex flex-col items-center justify-center text-white/50 space-y-6">
                        <div className="bg-white/10 p-6 rounded-full backdrop-blur-sm border border-white/10 shadow-inner">
                            <svg className="w-16 h-16 opacity-40 animate-pulse text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                            </svg>
                        </div>
                        <div className="text-center space-y-2">
                            <p className="text-lg font-medium text-white tracking-wide">Ready to help вам!</p>
                            <p className="text-sm italic opacity-70">"Add a meeting tomorrow at 3 PM"</p>
                        </div>
                    </div>
                ) : (
                    messages.map((msg, idx) => (
                        <Message key={idx} role={msg.role} content={msg.content} />
                    ))
                )}
                {isLoading && (
                    <div className="flex justify-start mb-4">
                        <div className="glass px-5 py-4 rounded-2xl rounded-tl-none shadow-sm flex items-center space-x-2">
                            <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                            <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                            <div className="w-2 h-2 bg-pink-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <form onSubmit={handleSubmit} className="p-6 bg-white/30 backdrop-blur-2xl border-t border-white/20">
                <div className="flex items-center space-x-4 bg-white/50 rounded-2xl p-2 shadow-inner border border-white/40 focus-within:border-indigo-400/50 transition-colors">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder="Ask me to manage your tasks..."
                        disabled={isLoading}
                        className="flex-1 bg-transparent px-4 py-3 text-gray-900 placeholder-gray-500 font-medium focus:outline-none disabled:opacity-50"
                    />
                    <button
                        type="submit"
                        disabled={!input.trim() || isLoading}
                        className="p-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-xl
                                 hover:from-indigo-700 hover:to-purple-700 disabled:from-gray-400 disabled:to-gray-500
                                 transition-all duration-300 shadow-lg hover:shadow-indigo-500/30 active:scale-95 flex items-center justify-center group"
                    >
                        <svg className="w-5 h-5 group-hover:translate-x-1 group-hover:-translate-y-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                        </svg>
                    </button>
                </div>
            </form>
        </div>
    );
};

export default ChatBox;
