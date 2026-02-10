'use client';

import React, { useState, useEffect } from 'react';
import ChatBox from '@/components/ChatBox';
import Link from 'next/link';

interface ChatMessage {
    role: 'user' | 'assistant';
    content: string;
}

export default function ChatPage() {
    const [messages, setMessages] = useState<ChatMessage[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [conversationId, setConversationId] = useState<string | null>(null);

    // Load conversation ID from local storage on mount
    useEffect(() => {
        const savedId = localStorage.getItem('todo_conv_id');
        if (savedId) setConversationId(savedId);
    }, []);

    const handleSendMessage = async (content: string) => {
        // Add user message to UI
        const userMsg: ChatMessage = { role: 'user', content };
        setMessages((prev) => [...prev, userMsg]);
        setIsLoading(true);

        try {
            const token = process.env.NEXT_PUBLIC_DEV_TOKEN || localStorage.getItem('auth_token');


            const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/chat/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`,
                },
                body: JSON.stringify({
                    message: content,
                    conversation_id: conversationId,
                }),
            });

            if (!response.ok) {
                throw new Error('Failed to send message');
            }

            const data = await response.json();

            // Update context and messages
            if (data.conversation_id && data.conversation_id !== conversationId) {
                setConversationId(data.conversation_id);
                localStorage.setItem('todo_conv_id', data.conversation_id);
            }

            const aiMsg: ChatMessage = { role: 'assistant', content: data.reply };
            setMessages((prev) => [...prev, aiMsg]);
        } catch (error) {
            console.error('Chat error:', error);
            const errorMsg: ChatMessage = {
                role: 'assistant',
                content: 'I am sorry, I encountered an error connecting to the task service. Please make sure you are logged in.'
            };
            setMessages((prev) => [...prev, errorMsg]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleClearHistory = () => {
        setMessages([]);
        setConversationId(null);
        localStorage.removeItem('todo_conv_id');
    };

    return (
        <main className="h-screen flex flex-col items-center justify-center p-4 md:p-6 overflow-hidden">
            <div className="w-full max-w-5xl h-full flex flex-col">
                <header className="flex flex-col md:flex-row justify-between items-center mb-6 gap-4">
                    <div className="flex items-center space-x-4">
                        <Link href="/" className="text-white hover:opacity-80 transition-opacity">
                            <span className="text-2xl font-bold bg-white/20 px-3 py-1 rounded-lg backdrop-blur-sm">←</span>
                        </Link>
                        <div>
                            <h1 className="text-3xl font-extrabold text-white tracking-tight drop-shadow-md">
                                AI Task Manager
                            </h1>
                            <div className="flex items-center space-x-2">
                                <span className="text-indigo-100 text-xs font-semibold tracking-wider uppercase">Phase III</span>
                                <span className="h-1 w-1 bg-indigo-200 rounded-full"></span>
                                <span className="text-indigo-100 text-xs font-medium">Conversational Intelligence</span>
                            </div>
                        </div>
                    </div>

                    <button
                        onClick={handleClearHistory}
                        className="glass px-5 py-2 rounded-full text-white text-sm font-semibold 
                                 hover:bg-red-500/30 hover:backdrop-blur-xl transition-all duration-300
                                 border border-white/20 flex items-center group shadow-lg"
                    >
                        <svg className="w-4 h-4 mr-2 group-hover:rotate-12 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                        </svg>
                        Clear History
                    </button>
                </header>

                <div className="flex-1 min-h-0">
                    <ChatBox
                        messages={messages}
                        onSendMessage={handleSendMessage}
                        isLoading={isLoading}
                    />
                </div>

                <footer className="mt-4 text-center">
                    <p className="text-white/60 text-xs font-medium tracking-wide">
                        Powered by Antigravity AI • Seamless Task Orchestration
                    </p>
                </footer>
            </div>
        </main>
    );
}
