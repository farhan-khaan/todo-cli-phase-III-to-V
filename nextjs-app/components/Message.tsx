import React from 'react';

interface MessageProps {
    role: 'user' | 'assistant';
    content: string;
}

const Message: React.FC<MessageProps> = ({ role, content }) => {
    const isUser = role === 'user';

    return (
        <div className={`flex w-full ${isUser ? 'justify-end' : 'justify-start'}`}>
            <div
                className={`max-w-[85%] rounded-3xl px-6 py-4 shadow-xl transition-all duration-300 transform hover:scale-[1.01] ${isUser
                    ? 'bg-gradient-to-br from-indigo-600 to-purple-600 text-white rounded-tr-none border border-white/20'
                    : 'glass text-gray-900 rounded-tl-none border border-white/40'
                    }`}
            >
                <div className={`text-[10px] font-bold uppercase tracking-widest mb-1 opacity-60 ${isUser ? 'text-indigo-100' : 'text-indigo-600'}`}>
                    {isUser ? 'You' : 'Assistant'}
                </div>
                <p className="text-sm md:text-base whitespace-pre-wrap leading-relaxed font-medium">
                    {content}
                </p>
            </div>
        </div>
    );
};

export default Message;
