import React, { useState, useEffect, useRef } from 'react';
import { apiService } from '../services/api';
import {
  MessageSquare,
  Send,
  Bot,
  User,
  Sparkles,
  Trash2,
  Lightbulb,
  Clock,
  Zap,
  Loader2,
  AlertCircle,
  CheckCircle,
  Settings,
  Key,
  X,
  Brain,
} from 'lucide-react';
import clsx from 'clsx';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  intent?: string;
}

interface AIStatus {
  ai_enabled: boolean;
  model: string | null;
  deepseek_installed: boolean;
  api_key_configured: boolean;
}

const ChatbotPage: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(true);
  const [aiStatus, setAiStatus] = useState<AIStatus | null>(null);
  const [showConfig, setShowConfig] = useState(false);
  const [apiKey, setApiKey] = useState('');
  const [selectedModel, setSelectedModel] = useState('deepseek-chat');
  const [configuring, setConfiguring] = useState(false);
  const [configError, setConfigError] = useState<string | null>(null);
  const [configSuccess, setConfigSuccess] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  // Load chat history, suggestions, and AI status on mount
  useEffect(() => {
    loadChatHistory();
    loadSuggestions();
    loadAIStatus();
  }, []);

  // Scroll to bottom when messages change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadAIStatus = async () => {
    try {
      const response = await apiService.getChatbotStatus();
      if (response.data.success) {
        setAiStatus({
          ai_enabled: response.data.ai_enabled,
          model: response.data.model,
          deepseek_installed: response.data.deepseek_installed,
          api_key_configured: response.data.api_key_configured,
        });
      }
    } catch (err) {
      console.log('Failed to load AI status');
    }
  };

  const loadChatHistory = async () => {
    try {
      const response = await apiService.getChatHistory(50);
      if (response.data.success && response.data.history) {
        setMessages(response.data.history);
      }
    } catch (err) {
      console.log('No previous chat history');
    }
  };

  const loadSuggestions = async () => {
    try {
      const response = await apiService.getChatSuggestions();
      if (response.data.success) {
        setSuggestions(response.data.suggestions);
      }
    } catch (err) {
      setSuggestions([
        "What is Q-IDS?",
        "What datasets are supported?",
        "How does the quantum kernel work?",
        "What ML models are available?",
        "Explain the detection workflow",
        "What attack types can be detected?"
      ]);
    }
  };

  const configureAI = async () => {
    if (!apiKey.trim()) {
      setConfigError('Please enter an API key');
      return;
    }

    setConfiguring(true);
    setConfigError(null);
    setConfigSuccess(false);

    try {
      const response = await apiService.configureChatbot(apiKey.trim(), selectedModel);
      if (response.data.success) {
        setConfigSuccess(true);
        setApiKey('');
        await loadAIStatus();
        setTimeout(() => {
          setShowConfig(false);
          setConfigSuccess(false);
        }, 2000);
      }
    } catch (err: any) {
      setConfigError(err.response?.data?.detail || 'Failed to configure AI');
    } finally {
      setConfiguring(false);
    }
  };

  const sendMessage = async (messageText?: string) => {
    const text = messageText || inputValue.trim();
    if (!text) return;

    setError(null);
    setInputValue('');
    setShowSuggestions(false);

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
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to send message. Please try again.');
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  };

  const clearChat = async () => {
    try {
      await apiService.clearChatHistory();
      setMessages([]);
      setShowSuggestions(true);
    } catch (err) {
      setError('Failed to clear chat history');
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
      minute: '2-digit' 
    });
  };

  const renderContent = (content: string) => {
    const lines = content.split('\n');
    return lines.map((line, i) => {
      let formattedLine = line.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
      formattedLine = formattedLine.replace(/`([^`]+)`/g, '<code class="bg-dark-border px-1 rounded text-quantum">$1</code>');
      if (formattedLine.startsWith('• ') || formattedLine.startsWith('- ')) {
        formattedLine = `<span class="ml-2">${formattedLine}</span>`;
      }
      
      return (
        <span key={i} className="block" dangerouslySetInnerHTML={{ __html: formattedLine }} />
      );
    });
  };

  return (
    <div className="h-full flex flex-col bg-dark-bg">
      {/* Header */}
      <div className="flex-shrink-0 bg-dark-card border-b border-dark-border px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-quantum to-purple-600 flex items-center justify-center">
              <Bot className="w-6 h-6 text-white" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                Q-IDS AI Assistant
                {aiStatus?.ai_enabled && (
                  <span className="flex items-center gap-1 text-xs bg-green-500/20 text-green-400 px-2 py-0.5 rounded-full">
                    <Brain className="w-3 h-3" />
                    DeepSeek Powered
                  </span>
                )}
              </h2>
              <p className="text-xs text-slate-400">
                {aiStatus?.ai_enabled 
                  ? `Using ${aiStatus.model} • Real-time AI responses`
                  : 'Configure DeepSeek API key to enable AI responses'
                }
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowConfig(true)}
              className="flex items-center gap-2 px-3 py-2 text-sm text-slate-400 hover:text-quantum hover:bg-dark-border/50 rounded-lg transition-colors"
              title="Configure AI"
            >
              <Key className="w-4 h-4" />
              {!aiStatus?.ai_enabled && <span>Configure AI</span>}
            </button>
            <button
              onClick={clearChat}
              className="flex items-center gap-2 px-3 py-2 text-sm text-slate-400 hover:text-critical hover:bg-dark-border/50 rounded-lg transition-colors"
            >
              <Trash2 className="w-4 h-4" />
              Clear Chat
            </button>
          </div>
        </div>
      </div>

      {/* AI Configuration Modal */}
      {showConfig && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-dark-card border border-dark-border rounded-xl p-6 w-full max-w-md mx-4">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <Key className="w-5 h-5 text-quantum" />
                Configure AI Assistant
              </h3>
              <button
                onClick={() => setShowConfig(false)}
                className="text-slate-400 hover:text-white"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm text-slate-400 mb-2">
                  DeepSeek API Key
                </label>
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="sk-..."
                  className="w-full bg-dark-bg border border-dark-border rounded-lg px-4 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-quantum"
                />
                <p className="text-xs text-slate-500 mt-1">
                  Get your API key from{' '}
                  <a 
                    href="https://platform.deepseek.com/api_keys" 
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="text-quantum hover:underline"
                  >
                    platform.deepseek.com
                  </a>
                </p>
              </div>

              <div>
                <label className="block text-sm text-slate-400 mb-2">
                  Model
                </label>
                <select
                  value={selectedModel}
                  onChange={(e) => setSelectedModel(e.target.value)}
                  className="w-full bg-dark-bg border border-dark-border rounded-lg px-4 py-2 text-white focus:outline-none focus:border-quantum"
                >
                  <option value="deepseek-chat">DeepSeek-V3 (Best Value)</option>
                  <option value="deepseek-reasoner">DeepSeek-R1 (Reasoning)</option>
                </select>
              </div>

              {configError && (
                <div className="flex items-center gap-2 text-red-400 text-sm">
                  <AlertCircle className="w-4 h-4" />
                  {configError}
                </div>
              )}

              {configSuccess && (
                <div className="flex items-center gap-2 text-green-400 text-sm">
                  <CheckCircle className="w-4 h-4" />
                  AI configured successfully!
                </div>
              )}

              <button
                onClick={configureAI}
                disabled={configuring || !apiKey.trim()}
                className={clsx(
                  'w-full py-3 rounded-lg font-medium transition-all flex items-center justify-center gap-2',
                  apiKey.trim() && !configuring
                    ? 'bg-quantum text-white hover:bg-quantum/80'
                    : 'bg-dark-border text-slate-500 cursor-not-allowed'
                )}
              >
                {configuring ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Configuring...
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4" />
                    Enable AI Assistant
                  </>
                )}
              </button>

              {/* Current Status */}
              {aiStatus && (
                <div className="pt-4 border-t border-dark-border">
                  <h4 className="text-sm font-medium text-slate-300 mb-2">Current Status</h4>
                  <div className="space-y-1 text-sm">
                    <div className="flex items-center gap-2">
                      <span className={clsx(
                        'w-2 h-2 rounded-full',
                        aiStatus.ai_enabled ? 'bg-green-500' : 'bg-red-500'
                      )} />
                      <span className="text-slate-400">
                        AI: {aiStatus.ai_enabled ? 'Enabled' : 'Disabled'}
                      </span>
                    </div>
                    {aiStatus.model && (
                      <div className="flex items-center gap-2 text-slate-400">
                        <Brain className="w-3 h-3" />
                        Model: {aiStatus.model}
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4">
        {/* Welcome message when no messages */}
        {messages.length === 0 && (
          <div className="text-center py-8">
            <div className="w-20 h-20 mx-auto mb-4 rounded-full bg-gradient-to-br from-quantum/20 to-purple-600/20 flex items-center justify-center">
              <Bot className="w-10 h-10 text-quantum" />
            </div>
            <h3 className="text-xl font-semibold text-white mb-2">
              Welcome to Q-IDS AI Assistant!
            </h3>
            <p className="text-slate-400 max-w-md mx-auto mb-4">
              {aiStatus?.ai_enabled 
                ? "I'm powered by DeepSeek AI and can answer any question about the Q-IDS system dynamically!"
                : "Configure a DeepSeek API key to unlock intelligent AI responses."
              }
            </p>
            {!aiStatus?.ai_enabled && (
              <button
                onClick={() => setShowConfig(true)}
                className="inline-flex items-center gap-2 px-4 py-2 bg-quantum text-white rounded-lg hover:bg-quantum/80 transition-colors"
              >
                <Key className="w-4 h-4" />
                Configure AI Now
              </button>
            )}
          </div>
        )}

        {/* Suggestions */}
        {showSuggestions && messages.length === 0 && suggestions.length > 0 && (
          <div className="max-w-3xl mx-auto mt-6">
            <div className="flex items-center gap-2 text-sm text-slate-400 mb-3">
              <Lightbulb className="w-4 h-4" />
              <span>Try asking:</span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {suggestions.map((suggestion, index) => (
                <button
                  key={index}
                  onClick={() => sendMessage(suggestion)}
                  className="text-left px-4 py-3 bg-dark-card border border-dark-border rounded-lg hover:border-quantum/50 hover:bg-dark-card/80 transition-all duration-200 group"
                >
                  <span className="text-slate-300 group-hover:text-white transition-colors">
                    {suggestion}
                  </span>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Chat Messages */}
        <div className="max-w-3xl mx-auto space-y-4">
          {messages.map((message, index) => (
            <div
              key={index}
              className={clsx(
                'flex gap-3',
                message.role === 'user' ? 'flex-row-reverse' : 'flex-row'
              )}
            >
              <div
                className={clsx(
                  'flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center',
                  message.role === 'user'
                    ? 'bg-blue-600'
                    : 'bg-gradient-to-br from-quantum to-purple-600'
                )}
              >
                {message.role === 'user' ? (
                  <User className="w-4 h-4 text-white" />
                ) : (
                  <Bot className="w-4 h-4 text-white" />
                )}
              </div>

              <div
                className={clsx(
                  'flex-1 max-w-[80%] rounded-2xl px-4 py-3',
                  message.role === 'user'
                    ? 'bg-blue-600 text-white rounded-tr-sm'
                    : 'bg-dark-card border border-dark-border text-slate-200 rounded-tl-sm'
                )}
              >
                <div className="text-sm leading-relaxed whitespace-pre-wrap">
                  {message.role === 'assistant' 
                    ? renderContent(message.content)
                    : message.content
                  }
                </div>
                <div
                  className={clsx(
                    'flex items-center gap-2 mt-2 text-xs',
                    message.role === 'user' ? 'text-blue-200' : 'text-slate-500'
                  )}
                >
                  <Clock className="w-3 h-3" />
                  <span>{formatTime(message.timestamp)}</span>
                  {message.intent === 'ai_generated' && message.role === 'assistant' && (
                    <>
                      <span className="mx-1">•</span>
                      <span className="text-quantum flex items-center gap-1">
                        <Brain className="w-3 h-3" />
                        AI Generated
                      </span>
                    </>
                  )}
                </div>
              </div>
            </div>
          ))}

          {/* Loading indicator */}
          {isLoading && (
            <div className="flex gap-3">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-quantum to-purple-600 flex items-center justify-center">
                <Bot className="w-4 h-4 text-white" />
              </div>
              <div className="bg-dark-card border border-dark-border rounded-2xl rounded-tl-sm px-4 py-3">
                <div className="flex items-center gap-2 text-slate-400">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span className="text-sm">
                    {aiStatus?.ai_enabled ? 'AI is thinking...' : 'Processing...'}
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* Error message */}
          {error && (
            <div className="max-w-3xl mx-auto">
              <div className="flex items-center gap-2 px-4 py-3 bg-red-900/20 border border-red-500/30 rounded-lg text-red-400">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span className="text-sm">{error}</span>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Area */}
      <div className="flex-shrink-0 bg-dark-card border-t border-dark-border px-6 py-4">
        <div className="max-w-3xl mx-auto">
          <div className="flex gap-3">
            <div className="flex-1 relative">
              <textarea
                ref={inputRef}
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyDown={handleKeyPress}
                placeholder={aiStatus?.ai_enabled 
                  ? "Ask me anything about Q-IDS..." 
                  : "Configure DeepSeek API for intelligent responses..."
                }
                rows={1}
                className="w-full bg-dark-bg border border-dark-border rounded-xl px-4 py-3 pr-12 text-white placeholder-slate-500 focus:outline-none focus:border-quantum/50 focus:ring-1 focus:ring-quantum/50 resize-none transition-all"
                style={{ minHeight: '48px', maxHeight: '120px' }}
              />
              <button
                onClick={() => sendMessage()}
                disabled={!inputValue.trim() || isLoading}
                className={clsx(
                  'absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-lg transition-all',
                  inputValue.trim() && !isLoading
                    ? 'bg-quantum text-white hover:bg-quantum/80'
                    : 'bg-dark-border text-slate-500 cursor-not-allowed'
                )}
              >
                {isLoading ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  <Send className="w-5 h-5" />
                )}
              </button>
            </div>
          </div>
          <p className="text-xs text-slate-500 mt-2 text-center">
            Press Enter to send • Shift+Enter for new line
            {aiStatus?.ai_enabled && (
              <span className="text-quantum ml-2">• Powered by {aiStatus.model} (DeepSeek)</span>
            )}
          </p>
        </div>
      </div>
    </div>
  );
};

export default ChatbotPage;
