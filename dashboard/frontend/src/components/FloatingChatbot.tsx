import React, { useState, useEffect, useRef } from 'react';
import { apiService } from '../services/api';
import {
  MessageSquare,
  Send,
  Bot,
  User,
  X,
  Loader2,
  Clock,
  Brain,
  Minimize2,
  Trash2,
} from 'lucide-react';
import clsx from 'clsx';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  intent?: string;
}

const FloatingChatbot: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (isOpen && messages.length === 0) {
      loadChatHistory();
    }
  }, [isOpen]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [isOpen]);

  const loadChatHistory = async () => {
    try {
      const response = await apiService.getChatHistory(50);
      if (response.data.success && response.data.history) {
        setMessages(response.data.history);
      }
    } catch {
      // No history
    }
  };

  const sendMessage = async (messageText?: string) => {
    const text = messageText || inputValue.trim();
    if (!text) return;

    setInputValue('');
    const userMessage: Message = {
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    };
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const response = await apiService.sendChatMessage(text);
      const assistantMessage: Message = {
        role: 'assistant',
        content: response.data.response,
        timestamp: response.data.timestamp,
        intent: response.data.intent,
      };
      setMessages(prev => [...prev, assistantMessage]);
    } catch {
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const clearChat = async () => {
    try {
      await apiService.clearChatHistory();
      setMessages([]);
    } catch {
      // ignore
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const formatTime = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString([], {
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const renderContent = (content: string) => {
    const lines = content.split('\n');
    return lines.map((line, i) => {
      let formatted = line.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
      formatted = formatted.replace(
        /`([^`]+)`/g,
        '<code class="bg-dark-border px-1 rounded text-quantum text-xs">$1</code>'
      );
      return (
        <span
          key={i}
          className="block"
          dangerouslySetInnerHTML={{ __html: formatted }}
        />
      );
    });
  };

  return (
    <>
      {/* Floating Button */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="fixed bottom-6 right-6 z-50 w-14 h-14 rounded-full bg-gradient-to-br from-quantum to-purple-600 text-white shadow-lg shadow-quantum/30 hover:scale-110 transition-transform flex items-center justify-center"
          title="AI Assistant"
        >
          <MessageSquare className="w-6 h-6" />
        </button>
      )}

      {/* Chat Window */}
      {isOpen && (
        <div className="fixed bottom-6 right-6 z-50 w-96 h-[560px] bg-dark-card border border-dark-border rounded-2xl shadow-2xl shadow-black/50 flex flex-col overflow-hidden">
          {/* Header */}
          <div className="flex-shrink-0 bg-gradient-to-r from-quantum/20 to-purple-600/20 border-b border-dark-border px-4 py-3 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-quantum to-purple-600 flex items-center justify-center">
                <Bot className="w-4 h-4 text-white" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-white">Q-IDS Assistant</h3>
                <p className="text-[10px] text-slate-400 flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-green-500 inline-block" />
                  DeepSeek Powered
                </p>
              </div>
            </div>
            <div className="flex items-center gap-1">
              <button
                onClick={clearChat}
                className="p-1.5 text-slate-400 hover:text-critical rounded-lg hover:bg-dark-border/50 transition-colors"
                title="Clear chat"
              >
                <Trash2 className="w-4 h-4" />
              </button>
              <button
                onClick={() => setIsOpen(false)}
                className="p-1.5 text-slate-400 hover:text-white rounded-lg hover:bg-dark-border/50 transition-colors"
                title="Minimize"
              >
                <Minimize2 className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto px-3 py-3 space-y-3">
            {messages.length === 0 && (
              <div className="text-center py-8">
                <Bot className="w-10 h-10 mx-auto text-quantum/50 mb-2" />
                <p className="text-xs text-slate-500">
                  Ask me anything about Q-IDS!
                </p>
                <div className="mt-3 space-y-1.5">
                  {[
                    'What is Q-IDS?',
                    'What attacks can be detected?',
                    'How does quantum kernel work?',
                  ].map((q, i) => (
                    <button
                      key={i}
                      onClick={() => sendMessage(q)}
                      className="block w-full text-left text-xs px-3 py-2 bg-dark-bg border border-dark-border rounded-lg text-slate-400 hover:text-white hover:border-quantum/40 transition-all"
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((message, index) => (
              <div
                key={index}
                className={clsx(
                  'flex gap-2',
                  message.role === 'user' ? 'flex-row-reverse' : 'flex-row'
                )}
              >
                <div
                  className={clsx(
                    'flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center mt-0.5',
                    message.role === 'user'
                      ? 'bg-blue-600'
                      : 'bg-gradient-to-br from-quantum to-purple-600'
                  )}
                >
                  {message.role === 'user' ? (
                    <User className="w-3 h-3 text-white" />
                  ) : (
                    <Bot className="w-3 h-3 text-white" />
                  )}
                </div>

                <div
                  className={clsx(
                    'max-w-[80%] rounded-xl px-3 py-2',
                    message.role === 'user'
                      ? 'bg-blue-600 text-white rounded-tr-sm'
                      : 'bg-dark-bg border border-dark-border text-slate-200 rounded-tl-sm'
                  )}
                >
                  <div className="text-xs leading-relaxed whitespace-pre-wrap">
                    {message.role === 'assistant'
                      ? renderContent(message.content)
                      : message.content}
                  </div>
                  <div
                    className={clsx(
                      'flex items-center gap-1 mt-1 text-[10px]',
                      message.role === 'user'
                        ? 'text-blue-200'
                        : 'text-slate-500'
                    )}
                  >
                    <Clock className="w-2.5 h-2.5" />
                    <span>{formatTime(message.timestamp)}</span>
                    {message.intent === 'ai_generated' &&
                      message.role === 'assistant' && (
                        <span className="text-quantum flex items-center gap-0.5 ml-1">
                          <Brain className="w-2.5 h-2.5" />
                          AI
                        </span>
                      )}
                  </div>
                </div>
              </div>
            ))}

            {isLoading && (
              <div className="flex gap-2">
                <div className="flex-shrink-0 w-6 h-6 rounded-full bg-gradient-to-br from-quantum to-purple-600 flex items-center justify-center">
                  <Bot className="w-3 h-3 text-white" />
                </div>
                <div className="bg-dark-bg border border-dark-border rounded-xl rounded-tl-sm px-3 py-2">
                  <Loader2 className="w-4 h-4 animate-spin text-quantum" />
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <div className="flex-shrink-0 border-t border-dark-border px-3 py-2">
            <div className="flex gap-2">
              <textarea
                ref={inputRef}
                value={inputValue}
                onChange={e => setInputValue(e.target.value)}
                onKeyDown={handleKeyPress}
                placeholder="Ask about Q-IDS..."
                rows={1}
                className="flex-1 bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-quantum/50 resize-none"
                style={{ minHeight: '36px', maxHeight: '72px' }}
              />
              <button
                onClick={() => sendMessage()}
                disabled={!inputValue.trim() || isLoading}
                className={clsx(
                  'self-end p-2 rounded-lg transition-all',
                  inputValue.trim() && !isLoading
                    ? 'bg-quantum text-white hover:bg-quantum/80'
                    : 'bg-dark-border text-slate-500 cursor-not-allowed'
                )}
              >
                {isLoading ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <Send className="w-4 h-4" />
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default FloatingChatbot;
