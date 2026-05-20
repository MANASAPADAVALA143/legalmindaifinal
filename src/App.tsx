import { useState, useEffect, useRef } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import {
  Scale,
  Mic,
  BookOpen,
  Globe,
  Zap,
  BarChart3,
  Lock,
  MessageSquare,
  Search,
  FileCheck,
  CheckCircle2,
  ChevronDown,
  Menu,
  X,
  ArrowRight,
  Star,
  Users,
  Clock,
  Target,
  Play,
  ArrowUp,
  DollarSign,
} from 'lucide-react';
import { demoQuery } from './services/api';
import type { DemoCitation, DemoQueryResponse } from './types/api';
import { ProtectedRoute } from './components/ProtectedRoute';
import { LegalAnalysisDisplay } from './components/LegalAnalysis';
import Login from './pages/Login';
import Signup from './pages/Signup';
import Dashboard from './pages/Dashboard';
import Settings from './pages/Settings';
import Pricing from './pages/Pricing';
import VoiceIntakeLayout from './pages/voice-intake/VoiceIntakeLayout';
import VoiceIntakePage from './pages/voice-intake/VoiceIntakePage';
import VoiceIntakeAnalytics from './pages/voice-intake/VoiceIntakeAnalytics';
import ContractReview from './pages/ContractReview';

type SpeechRecognitionCtor = NonNullable<Window['SpeechRecognition'] | Window['webkitSpeechRecognition']>;

function LandingPage() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [activeDemo, setActiveDemo] = useState<number | null>(null);
  const [demoResult, setDemoResult] = useState<DemoQueryResponse | null>(null);
  const [demoLoading, setDemoLoading] = useState(false);
  const [demoError, setDemoError] = useState<string | null>(null);
  const [demoCitations, setDemoCitations] = useState<DemoCitation[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [voiceSupported, setVoiceSupported] = useState(false);
  const [voiceError, setVoiceError] = useState<string | null>(null);
  const [voiceTranscript, setVoiceTranscript] = useState('');
  const [activeFaq, setActiveFaq] = useState<number | null>(null);
  const [scrolled, setScrolled] = useState(false);
  const [showBackToTop, setShowBackToTop] = useState(false);
  const [visibleSections, setVisibleSections] = useState<Set<string>>(new Set());
  const [demoJurisdiction, setDemoJurisdiction] = useState<'us' | 'in'>('us');
  const recognitionRef = useRef<InstanceType<SpeechRecognitionCtor> | null>(null);

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 50);
      setShowBackToTop(window.scrollY > 500);
    };

    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  useEffect(() => {
    // Web Speech API setup (guarded for SSR)
    if (typeof window === 'undefined') return;
    const SpeechRecognition: SpeechRecognitionCtor | undefined =
      window.SpeechRecognition ?? window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setVoiceSupported(false);
      return;
    }
    setVoiceSupported(true);
    const recognition = new SpeechRecognition();
    recognition.lang = 'en-IN';
    recognition.interimResults = true;
    recognition.continuous = false;

    recognition.onresult = (event) => {
      const transcript = Array.from(event.results as ArrayLike<SpeechRecognitionResult>)
        .map((result) => result[0]?.transcript ?? '')
        .join(' ');
      setVoiceTranscript(transcript);
    };

    recognition.onerror = () => {
      setIsListening(false);
      setVoiceError('Could not access microphone. Please check browser permissions.');
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognitionRef.current = recognition;
  }, []);

  const runDemoQuery = async (query: string) => {
    setDemoError(null);
    setVoiceError(null);
    setDemoLoading(true);
    setDemoResult(null);
    setDemoCitations([]);
    try {
      const result = await demoQuery(query, demoJurisdiction);
      setDemoResult(result);
      const rawCitations = result.citations ?? [];
      setDemoCitations(
        rawCitations.map((c) => (typeof c === 'string' ? { caseName: c } : c))
      );
    } catch (err: unknown) {
      setDemoError(err instanceof Error ? err.message : 'Something went wrong. Please try again.');
    } finally {
      setDemoLoading(false);
    }
  };

  const handleDemoClick = (index: number) => {
    setActiveDemo(index);
    void runDemoQuery(demoQueries[index].query);
  };

  const handleTryAnother = () => {
    setActiveDemo(null);
    setDemoResult(null);
    setDemoCitations([]);
    setDemoError(null);
    setVoiceTranscript('');
  };

  const toggleListening = () => {
    if (!voiceSupported || !recognitionRef.current) return;
    setVoiceError(null);
    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      setVoiceTranscript('');
      setIsListening(true);
      recognitionRef.current.start();
    }
  };

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            setVisibleSections((prev) => new Set(prev).add(entry.target.id));
          }
        });
      },
      { threshold: 0.1 }
    );

    document.querySelectorAll('section[id]').forEach((section) => {
      observer.observe(section);
    });

    return () => observer.disconnect();
  }, []);

  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const demoQueriesUS = [
    {
      query: 'Client slipped on wet floor in grocery store. Can we sue for premises liability?',
      response: 'Analyzing premises liability case...',
    },
    {
      query: 'What are the requirements for a valid contract in Texas?',
      response: 'Analyzing contract law requirements...',
    },
    {
      query: 'Can we get punitive damages in a personal injury case?',
      response: 'Analyzing punitive damages eligibility...',
    },
  ];

  const demoQueriesIndia = [
    {
      query: 'Find cases related to Section 498A IPC',
      response:
        'Found 847 relevant cases. Key judgment: Sushil Kumar Sharma v. Union of India (2005) established guidelines to prevent misuse...',
    },
    {
      query: 'Can we get anticipatory bail for Section 302 IPC?',
      response: 'Analyzing anticipatory bail eligibility...',
    },
    {
      query: 'What is the current law on cryptocurrency in India?',
      response:
        'Post Internet and Mobile Association of India v. RBI (2020), crypto trading is legal. However, regulatory framework is evolving...',
    },
  ];

  const demoQueries = demoJurisdiction === 'us' ? demoQueriesUS : demoQueriesIndia;

  const features = [
    {
      icon: <Mic className="w-8 h-8" />,
      title: 'Voice-Powered Search',
      description: 'Ask legal questions naturally. Get instant answers with citations.',
    },
    {
      icon: <BookOpen className="w-8 h-8" />,
      title: 'Verified Case Law Database',
      description: 'Access millions of verified court cases from US and India. Always up-to-date and real.',
    },
    {
      icon: <Globe className="w-8 h-8" />,
      title: 'Multi-Jurisdictional',
      description: 'Works for US and India legal systems. Bilingual support (English/Hindi) for India market.',
    },
    {
      icon: <Zap className="w-8 h-8" />,
      title: 'Lightning Fast',
      description: 'Semantic search through millions of pages in under 2 seconds.',
    },
    {
      icon: <BarChart3 className="w-8 h-8" />,
      title: 'Case Analysis',
      description: 'Upload contracts/judgments. Get AI-powered summaries and insights.',
    },
    {
      icon: <Lock className="w-8 h-8" />,
      title: 'Secure & Private',
      description: 'End-to-end encryption. Your cases stay confidential.',
    },
  ];

  const stats = [
    { icon: <BookOpen />, label: 'Cases Indexed', value: 10000, suffix: '+' },
    { icon: <Users />, label: 'Lawyers Trust Us', value: 500, suffix: '+' },
    { icon: <Clock />, label: 'Avg Response Time', value: 2, suffix: ' sec' },
    { icon: <Target />, label: 'Accuracy Rate', value: 98, suffix: '%' },
  ];

  const useCases = [
    {
      title: 'Pre-Trial Research',
      description: 'Quickly find relevant precedents and build stronger arguments for your cases.',
      icon: <Search className="w-12 h-12" />,
    },
    {
      title: 'Client Consultations',
      description: 'Provide instant answers during meetings with voice-enabled legal research.',
      icon: <MessageSquare className="w-12 h-12" />,
    },
    {
      title: 'Document Review',
      description: 'Analyze contracts and legal documents with AI-powered insights.',
      icon: <FileCheck className="w-12 h-12" />,
    },
    {
      title: 'Courtroom Prep',
      description: 'Quick case lookups and citation verification before court appearances.',
      icon: <Scale className="w-12 h-12" />,
    },
  ];

  const testimonials = [
    {
      name: 'Adv. Priya Sharma',
      designation: 'Senior Advocate, Delhi High Court',
      location: 'New Delhi',
      quote:
        'LegalMind AI has transformed how I conduct research. What used to take hours now takes minutes. The voice search is a game-changer.',
      rating: 5,
    },
    {
      name: 'Adv. Rajesh Kumar',
      designation: 'Partner, Kumar & Associates',
      location: 'Mumbai',
      quote:
        'The multi-jurisdictional coverage and verified case database is exceptional. It has become an indispensable tool for my practice.',
      rating: 5,
    },
    {
      name: 'Adv. Meera Reddy',
      designation: 'Criminal Law Specialist',
      location: 'Bangalore',
      quote:
        'Accuracy and speed are crucial in legal work. LegalMind delivers both. The citation features save me countless hours.',
      rating: 5,
    },
  ];

  const faqs = [
    {
      question: 'Is my data secure?',
      answer:
        'Absolutely. We use end-to-end encryption for all data transfers. Your case information and queries are never stored or shared. We comply with international data protection regulations including GDPR and local privacy laws.',
    },
    {
      question: 'Which courts are covered?',
      answer:
        'We cover multiple jurisdictions: US Federal and State courts (4+ million cases via CourtListener), and India Supreme Court + High Courts. All cases are verified and real-time updated.',
    },
    {
      question: 'Can I upload my own documents?',
      answer:
        'Yes! You can upload contracts, judgments, or any legal documents in PDF format. Our AI will analyze them and provide summaries, key points, and relevant case citations.',
    },
    {
      question: 'Do you support multiple languages?',
      answer:
        'Yes! For India market, we support both English and Hindi. You can type or speak your queries in either language. US market uses English with legal terminology.',
    },
    {
      question: 'How accurate is the AI?',
      answer:
        'Our AI achieves 98% accuracy in legal research tasks. All answers come with citations to original judgments, allowing you to verify the information independently.',
    },
  ];

  const CountUp = ({ end, suffix = '', duration = 2000 }: { end: number; suffix?: string; duration?: number }) => {
    const [count, setCount] = useState(0);
    const countRef = useRef<HTMLSpanElement>(null);

    useEffect(() => {
      const observer = new IntersectionObserver(
        (entries) => {
          if (entries[0].isIntersecting) {
            let start = 0;
            const increment = end / (duration / 16);
            const timer = setInterval(() => {
              start += increment;
              if (start >= end) {
                setCount(end);
                clearInterval(timer);
              } else {
                setCount(Math.floor(start));
              }
            }, 16);
          }
        },
        { threshold: 0.5 }
      );

      if (countRef.current) {
        observer.observe(countRef.current);
      }

      return () => observer.disconnect();
    }, [end, duration]);

    return (
      <span ref={countRef}>
        {count}
        {suffix}
      </span>
    );
  };

  return (
    <div className="min-h-screen bg-white">
      <header
        className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
          scrolled ? 'bg-[#0A2540] shadow-lg py-4' : 'bg-transparent py-6'
        }`}
      >
        <div className="container mx-auto px-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Scale className="w-8 h-8 text-[#F6C445]" />
            <span className="text-2xl font-bold text-white">LegalMind AI</span>
          </div>

          <nav className="hidden md:flex items-center gap-8">
            <a href="#features" className="text-white hover:text-[#F6C445] transition-colors">
              Features
            </a>
            <a href="#how-it-works" className="text-white hover:text-[#F6C445] transition-colors">
              How It Works
            </a>
            <a href="#testimonials" className="text-white hover:text-[#F6C445] transition-colors">
              Testimonials
            </a>
            <a href="#faq" className="text-white hover:text-[#F6C445] transition-colors">
              FAQ
            </a>
            <button className="bg-[#F6C445] text-[#0A2540] px-6 py-2 rounded-lg font-semibold hover:bg-[#f5d068] transition-all transform hover:scale-105">
              Try Demo
            </button>
          </nav>

          <button className="md:hidden text-white" onClick={() => setMobileMenuOpen(!mobileMenuOpen)}>
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>

        {mobileMenuOpen && (
          <div className="md:hidden bg-[#0A2540] border-t border-gray-700 py-4 animate-slide-down">
            <nav className="container mx-auto px-4 flex flex-col gap-4">
              <a
                href="#features"
                className="text-white hover:text-[#F6C445] transition-colors"
                onClick={() => setMobileMenuOpen(false)}
              >
                Features
              </a>
              <a
                href="#how-it-works"
                className="text-white hover:text-[#F6C445] transition-colors"
                onClick={() => setMobileMenuOpen(false)}
              >
                How It Works
              </a>
              <a
                href="#testimonials"
                className="text-white hover:text-[#F6C445] transition-colors"
                onClick={() => setMobileMenuOpen(false)}
              >
                Testimonials
              </a>
              <a
                href="#faq"
                className="text-white hover:text-[#F6C445] transition-colors"
                onClick={() => setMobileMenuOpen(false)}
              >
                FAQ
              </a>
              <button className="bg-[#F6C445] text-[#0A2540] px-6 py-2 rounded-lg font-semibold">Try Demo</button>
            </nav>
          </div>
        )}
      </header>

      <section
        id="hero"
        className="relative min-h-screen flex items-center justify-center overflow-hidden pt-20"
        style={{
          background: 'linear-gradient(135deg, #0A2540 0%, #1a3a5a 50%, #0A2540 100%)',
        }}
      >
        <div className="absolute inset-0 opacity-10">
          <div
            className="absolute inset-0"
            style={{
              backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23F6C445' fill-opacity='0.4'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
            }}
          />
        </div>

        <div className="container mx-auto px-4 relative z-10">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div className={`space-y-8 ${visibleSections.has('hero') ? 'animate-fade-in-up' : 'opacity-0'}`}>
              <div className="inline-block bg-[#F6C445] bg-opacity-20 border border-[#F6C445] rounded-full px-4 py-2">
                <span className="text-[#F6C445] text-sm font-semibold">✨ Trusted by 500+ Legal Professionals</span>
              </div>

              <h1 className="text-5xl md:text-6xl lg:text-7xl font-bold text-white leading-tight">
                AI Legal Research Assistant for{' '}
                <span className="text-[#F6C445]">Legal Professionals</span>
              </h1>

              <p className="text-xl text-gray-300 leading-relaxed">
                Search millions of verified court cases in seconds. Voice-enabled. Multi-jurisdictional.
              </p>

              <div className="flex flex-col sm:flex-row gap-4">
                <button
                  onClick={() => {
                    window.location.href = '/signup';
                  }}
                  className="px-8 py-3 bg-amber-400 text-slate-900 rounded-lg font-semibold hover:bg-amber-300 transition-all transform hover:scale-105 shadow-lg flex items-center justify-center gap-2"
                >
                  Start Free Trial
                  <ArrowRight className="w-5 h-5" />
                </button>
                <button
                  onClick={() => {
                    window.location.href = '/login';
                  }}
                  className="px-8 py-3 border border-slate-700 text-slate-50 rounded-lg font-semibold hover:bg-slate-800 transition-all flex items-center justify-center gap-2"
                >
                  <Play className="w-5 h-5" />
                  Sign In
                </button>
              </div>

              <div className="flex items-center gap-6 pt-4">
                <div className="flex -space-x-3">
                  {[1, 2, 3, 4].map((i) => (
                    <div
                      key={i}
                      className="w-12 h-12 rounded-full bg-gradient-to-br from-[#F6C445] to-[#d4a83a] border-2 border-[#0A2540] flex items-center justify-center text-white font-bold"
                    >
                      {String.fromCharCode(64 + i)}
                    </div>
                  ))}
                </div>
                <div className="text-white">
                  <div className="flex items-center gap-1">
                    {[1, 2, 3, 4, 5].map((i) => (
                      <Star key={i} className="w-4 h-4 fill-[#F6C445] text-[#F6C445]" />
                    ))}
                  </div>
                  <p className="text-sm text-gray-300">Rated 4.9/5 by legal professionals</p>
                </div>
              </div>
            </div>

            <div className={`relative ${visibleSections.has('hero') ? 'animate-fade-in-right' : 'opacity-0'}`}>
              <div className="relative bg-white bg-opacity-10 backdrop-blur-lg rounded-2xl shadow-2xl border border-white border-opacity-20 p-8 transform hover:scale-105 transition-transform duration-500">
                <div className="space-y-4">
                  <div className="flex items-center gap-3 text-white">
                    <MessageSquare className="w-6 h-6 text-[#F6C445]" />
                    <span className="font-semibold">Chat Interface</span>
                  </div>

                  <div className="bg-gray-800 bg-opacity-50 rounded-lg p-4 text-gray-300">
                    <div className="flex items-start gap-3">
                      <div className="w-8 h-8 rounded-full bg-[#F6C445] flex items-center justify-center text-[#0A2540] font-bold flex-shrink-0">
                        U
                      </div>
                      <p>Find recent judgments on trademark infringement</p>
                    </div>
                  </div>

                  <div className="bg-[#F6C445] bg-opacity-10 rounded-lg p-4 text-white border border-[#F6C445] border-opacity-30">
                    <div className="flex items-start gap-3">
                      <Scale className="w-8 h-8 text-[#F6C445] flex-shrink-0" />
                      <div>
                        <p className="mb-2">
                          Found 234 relevant cases. Key judgment: <strong>Laxmikant V. Patel v. Chetanbhat Shah (2002)</strong>
                        </p>
                        <div className="flex items-center gap-2 text-sm text-gray-300">
                          <CheckCircle2 className="w-4 h-4 text-green-400" />
                          <span>Verified citation</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center justify-center gap-2 text-[#F6C445]">
                    <div className="w-2 h-2 bg-[#F6C445] rounded-full animate-pulse"></div>
                    <div
                      className="w-2 h-2 bg-[#F6C445] rounded-full animate-pulse"
                      style={{ animationDelay: '0.2s' }}
                    ></div>
                    <div
                      className="w-2 h-2 bg-[#F6C445] rounded-full animate-pulse"
                      style={{ animationDelay: '0.4s' }}
                    ></div>
                  </div>
                </div>
              </div>

              <div className="absolute -z-10 top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full h-full bg-[#F6C445] opacity-20 blur-3xl rounded-full"></div>
            </div>
          </div>
        </div>
      </section>

      <section id="features" className="py-20 bg-gradient-to-b from-white to-gray-50">
        <div className="container mx-auto px-4">
          <div className={`text-center mb-16 ${visibleSections.has('features') ? 'animate-fade-in-up' : 'opacity-0'}`}>
            <h2 className="text-4xl md:text-5xl font-bold text-[#0A2540] mb-4">
              Powerful Features for Modern Legal Practice
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Everything you need to conduct faster, smarter legal research
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <div
                key={index}
                className={`group bg-white rounded-2xl p-8 shadow-lg hover:shadow-2xl transition-all duration-300 border border-gray-100 hover:border-[#F6C445] hover:-translate-y-2 ${
                  visibleSections.has('features') ? 'animate-fade-in-up' : 'opacity-0'
                }`}
                style={{ animationDelay: `${index * 100}ms` }}
              >
                <div className="w-16 h-16 bg-gradient-to-br from-[#0A2540] to-[#1a3a5a] rounded-xl flex items-center justify-center text-[#F6C445] mb-6 group-hover:scale-110 transition-transform">
                  {feature.icon}
                </div>
                <h3 className="text-2xl font-bold text-[#0A2540] mb-3">{feature.title}</h3>
                <p className="text-gray-600 leading-relaxed">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="demo" className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className={`text-center mb-16 ${visibleSections.has('demo') ? 'animate-fade-in-up' : 'opacity-0'}`}>
            <h2 className="text-4xl md:text-5xl font-bold text-[#0A2540] mb-4">Try Interactive Demo</h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Click on a sample query or use your voice to see LegalMind AI in action
            </p>
          </div>

          <div className="max-w-4xl mx-auto">
            {/* Market Selector */}
            <div className="flex justify-center mb-8">
              <div className="inline-flex items-center gap-2 bg-white p-1 rounded-lg shadow-md border border-slate-200">
                <button
                  onClick={() => {
                    setDemoJurisdiction('us');
                    setActiveDemo(null);
                    setDemoResult(null);
                  }}
                  className={`px-6 py-2 rounded-md font-medium transition-all flex items-center gap-2 ${
                    demoJurisdiction === 'us'
                      ? 'bg-amber-400 text-slate-900 shadow-sm'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  <DollarSign className="w-4 h-4" />
                  US Market
                </button>
                <button
                  onClick={() => {
                    setDemoJurisdiction('in');
                    setActiveDemo(null);
                    setDemoResult(null);
                  }}
                  className={`px-6 py-2 rounded-md font-medium transition-all flex items-center gap-2 ${
                    demoJurisdiction === 'in'
                      ? 'bg-amber-400 text-slate-900 shadow-sm'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  <Globe className="w-4 h-4" />
                  India Market
                </button>
              </div>
            </div>

            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-6">
              <div className="grid md:grid-cols-3 gap-4 flex-1">
              {demoQueries.map((demo, index) => (
                <button
                  key={index}
                    onClick={() => handleDemoClick(index)}
                  className={`p-4 rounded-lg border-2 transition-all text-left ${
                    activeDemo === index
                      ? 'border-[#F6C445] bg-[#F6C445] bg-opacity-10'
                      : 'border-gray-200 hover:border-[#F6C445]'
                  }`}
                >
                  <p className="text-sm font-medium text-[#0A2540]">{demo.query}</p>
                </button>
              ))}
            </div>

              <div className="flex items-center gap-3">
                <button
                  type="button"
                  onClick={toggleListening}
                  disabled={!voiceSupported}
                  className={`flex items-center gap-2 px-4 py-3 rounded-lg border-2 text-sm font-semibold transition-all ${
                    isListening
                      ? 'border-red-500 text-red-500 bg-red-50'
                      : 'border-[#F6C445] text-[#0A2540] bg-[#F6C445] bg-opacity-10 hover:bg-opacity-20'
                  } disabled:opacity-50 disabled:cursor-not-allowed`}
                >
                  <Mic className="w-4 h-4" />
                  {isListening ? 'Listening…' : 'Speak your query'}
                </button>
                <div className="hidden sm:flex items-center gap-1">
                  <span className="w-1.5 h-5 rounded-full bg-[#F6C445] animate-pulse" />
                  <span
                    className={`w-1.5 h-5 rounded-full bg-[#F6C445] transition-all ${
                      isListening ? 'animate-pulse delay-150' : 'opacity-30'
                    }`}
                  />
                  <span
                    className={`w-1.5 h-5 rounded-full bg-[#F6C445] transition-all ${
                      isListening ? 'animate-pulse delay-300' : 'opacity-20'
                    }`}
                  />
                </div>
              </div>
            </div>

            {voiceError && (
              <div className="mb-4 bg-amber-50 border border-amber-200 text-amber-900 rounded-lg p-3 text-sm">
                {voiceError}
              </div>
            )}

            {voiceTranscript && (
              <div className="mb-4 bg-gray-50 border border-dashed border-gray-200 rounded-lg p-3 text-xs text-gray-600">
                <span className="font-semibold text-[#0A2540]">You said:</span>{' '}
                <span>{voiceTranscript}</span>
                {!demoLoading && (
                  <button
                    type="button"
                    onClick={() => runDemoQuery(voiceTranscript)}
                    className="ml-2 text-[#0A2540] font-semibold underline underline-offset-2"
                  >
                    Ask LegalMind
                  </button>
                )}
              </div>
            )}

            <div className="min-h-[180px]">
              {demoLoading && (
                <div className="bg-gradient-to-br from-[#0A2540] to-[#1a3a5a] rounded-2xl p-8 shadow-2xl animate-fade-in">
                  <div className="space-y-6 animate-pulse">
                    <div className="flex items-start gap-4">
                      <div className="w-10 h-10 rounded-full bg-[#F6C445] opacity-60" />
                      <div className="bg-white bg-opacity-10 rounded-lg p-4 flex-1">
                        <div className="h-4 bg-gray-500 bg-opacity-40 rounded w-3/4 mb-2" />
                        <div className="h-4 bg-gray-500 bg-opacity-30 rounded w-1/2" />
                      </div>
                    </div>
                    <div className="flex items-start gap-4">
                      <div className="w-10 h-10 rounded-full bg-[#F6C445] opacity-60" />
                      <div className="bg-[#F6C445] bg-opacity-20 border border-[#F6C445] rounded-lg p-4 flex-1">
                        <div className="h-4 bg-[#F6C445] bg-opacity-40 rounded w-full mb-2" />
                        <div className="h-4 bg-[#F6C445] bg-opacity-30 rounded w-4/5" />
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {!demoLoading && demoError && (
                <div className="bg-red-50 border border-red-200 text-red-700 rounded-xl p-4 text-sm animate-fade-in">
                  <p className="font-semibold mb-1">Something went wrong</p>
                  <p>{demoError}</p>
                </div>
              )}

              {!demoLoading && !demoError && demoResult && (
                <div className="bg-white rounded-2xl p-8 shadow-2xl animate-fade-in border border-slate-200">
                  {/* Show rationalisation if available, otherwise fallback to old format */}
                  {demoResult.conclusion ? (
                    <LegalAnalysisDisplay
                      analysis={{
                        query: demoResult.query,
                        conclusion: demoResult.conclusion,
                        confidence: demoResult.confidence ?? 0,
                        reasoning: demoResult.reasoning ?? [],
                        strategy: demoResult.strategy ?? [],
                        risks: demoResult.risks ?? [],
                        citations: Array.isArray(demoResult.citations)
                          ? demoResult.citations.map((c) =>
                              typeof c === 'string' ? c : c.caseName || ''
                            )
                          : [],
                        raw_analysis: demoResult.raw_analysis,
                        jurisdiction: demoResult.jurisdiction ?? 'us',
                        database_source: demoResult.database_source,
                        verified_cases: demoResult.verified_cases,
                        citation_urls: demoResult.citation_urls,
                      }}
                    />
                  ) : (
                    <div className="space-y-6">
                      <div className="flex items-start gap-4">
                        <div className="w-10 h-10 rounded-full bg-[#F6C445] flex items-center justify-center text-[#0A2540] font-bold flex-shrink-0">
                          U
                        </div>
                        <div className="bg-slate-50 rounded-lg p-4 flex-1">
                          <p className="text-slate-900">{demoResult.query}</p>
                        </div>
                      </div>

                      <div className="flex items-start gap-4">
                        <Scale className="w-10 h-10 text-[#F6C445] flex-shrink-0" />
                        <div className="bg-[#F6C445] bg-opacity-10 border border-[#F6C445] rounded-lg p-4 flex-1">
                          <p className="text-slate-900 mb-3">{demoResult.answer ?? demoResult.response}</p>

                          {demoCitations.length > 0 && (
                            <div className="mt-3 space-y-2">
                              <p className="text-xs uppercase tracking-wide text-[#0A2540] font-semibold">
                                Key citations
                              </p>
                              <ul className="space-y-1 text-sm text-slate-700 bg-white rounded-lg p-3">
                                {demoCitations.slice(0, 3).map((c, idx) => (
                                  <li key={`${c.caseName}-${idx}`} className="flex flex-col">
                                    <span className="font-semibold">{c.caseName}</span>
                                    {c.citation && (
                                      <span className="text-xs text-slate-600 opacity-80">{c.citation}</span>
                                    )}
                                    {c.excerpt && (
                                      <span className="text-xs text-slate-600 opacity-80 mt-1 line-clamp-2">
                                        "{c.excerpt}"
                                      </span>
                                    )}
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          <div className="flex flex-wrap items-center gap-4 text-sm text-[#0A2540] mt-4">
                            <div className="flex items-center gap-2">
                              <CheckCircle2 className="w-4 h-4" />
                              <span>
                                Response time:{' '}
                                {demoResult.responseTimeMs
                                  ? `${(demoResult.responseTimeMs / 1000).toFixed(2)} seconds`
                                  : '—'}
                              </span>
                            </div>
                            {typeof demoResult.confidence === 'number' && (
                              <div className="flex items-center gap-2">
                                <BarChart3 className="w-4 h-4" />
                                <span>Confidence: {(demoResult.confidence * 100).toFixed(0)}%</span>
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>

            <div className="flex flex-col sm:flex-row justify-center gap-4 mt-8">
              <button
                type="button"
                onClick={() => {
                  const defaultQuery = demoQueries[0]?.query ?? 'Find cases related to Section 498A IPC';
                  setActiveDemo(0);
                  void runDemoQuery(defaultQuery);
                }}
                className="bg-[#F6C445] text-[#0A2540] px-8 py-4 rounded-lg font-bold text-lg hover:bg-[#f5d068] transition-all transform hover:scale-105 shadow-lg"
              >
                Try It Yourself
              </button>
              <button
                type="button"
                onClick={handleTryAnother}
                className="border-2 border-[#0A2540] text-[#0A2540] px-8 py-4 rounded-lg font-semibold hover:bg-[#0A2540] hover:text-white transition-all"
              >
                Try another query
              </button>
            </div>
          </div>
        </div>
      </section>

      <section id="how-it-works" className="py-20 bg-gradient-to-b from-gray-50 to-white">
        <div className="container mx-auto px-4">
          <div
            className={`text-center mb-16 ${visibleSections.has('how-it-works') ? 'animate-fade-in-up' : 'opacity-0'}`}
          >
            <h2 className="text-4xl md:text-5xl font-bold text-[#0A2540] mb-4">How It Works</h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Three simple steps to faster legal research
            </p>
          </div>

          <div className="max-w-4xl mx-auto">
            <div className="relative">
              <div className="absolute left-8 top-0 bottom-0 w-1 bg-gradient-to-b from-[#F6C445] to-[#0A2540] hidden md:block"></div>

              {[
                {
                  icon: <Mic className="w-12 h-12" />,
                  title: 'Ask Your Question',
                  description: 'Type or speak your legal query in English or Hindi. Use natural language, just like talking to a colleague.',
                },
                {
                  icon: <Search className="w-12 h-12" />,
                  title: 'AI Searches Legal Database',
                  description: 'Our advanced AI scans through millions of verified court cases using semantic search technology.',
                },
                {
                  icon: <FileCheck className="w-12 h-12" />,
                  title: 'Get Cited Answers Instantly',
                  description: 'Receive accurate answers with proper citations and references to original judgments in under 2 seconds.',
                },
              ].map((step, index) => (
                <div
                  key={index}
                  className={`relative flex items-start gap-8 mb-12 ${
                    visibleSections.has('how-it-works') ? 'animate-fade-in-left' : 'opacity-0'
                  }`}
                  style={{ animationDelay: `${index * 200}ms` }}
                >
                  <div className="relative z-10">
                    <div className="w-16 h-16 rounded-full bg-gradient-to-br from-[#F6C445] to-[#d4a83a] flex items-center justify-center text-[#0A2540] shadow-lg">
                      {step.icon}
                    </div>
                    <div className="absolute -top-2 -right-2 w-8 h-8 rounded-full bg-[#0A2540] text-white flex items-center justify-center text-sm font-bold">
                      {index + 1}
                    </div>
                  </div>
                  <div className="flex-1 bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                    <h3 className="text-2xl font-bold text-[#0A2540] mb-3">{step.title}</h3>
                    <p className="text-gray-600 leading-relaxed">{step.description}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section id="stats" className="py-20 bg-gradient-to-br from-[#0A2540] to-[#1a3a5a] relative overflow-hidden">
        <div
          className="absolute inset-0 opacity-5"
          style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg width='100' height='100' viewBox='0 0 100 100' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M50 0L93.3 25v50L50 100L6.7 75V25z' fill='%23F6C445' fill-opacity='0.4'/%3E%3C/svg%3E")`,
          }}
        ></div>

        <div className="container mx-auto px-4 relative z-10">
          <div className={`text-center mb-16 ${visibleSections.has('stats') ? 'animate-fade-in-up' : 'opacity-0'}`}>
            <h2 className="text-4xl md:text-5xl font-bold text-white mb-4">Trusted by Legal Professionals</h2>
            <p className="text-xl text-gray-300 max-w-2xl mx-auto">Numbers that speak for themselves</p>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-8">
            {stats.map((stat, index) => (
              <div
                key={index}
                className={`text-center ${visibleSections.has('stats') ? 'animate-fade-in-up' : 'opacity-0'}`}
                style={{ animationDelay: `${index * 100}ms` }}
              >
                <div className="w-20 h-20 bg-[#F6C445] rounded-full flex items-center justify-center text-[#0A2540] mx-auto mb-4">
                  {stat.icon}
                </div>
                <div className="text-5xl font-bold text-[#F6C445] mb-2">
                  <CountUp end={stat.value} suffix={stat.suffix} />
                </div>
                <p className="text-gray-300 text-lg">{stat.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="use-cases" className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div
            className={`text-center mb-16 ${visibleSections.has('use-cases') ? 'animate-fade-in-up' : 'opacity-0'}`}
          >
            <h2 className="text-4xl md:text-5xl font-bold text-[#0A2540] mb-4">Built for Every Legal Scenario</h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              From courtroom to conference room, LegalMind AI has you covered
            </p>
          </div>

          <div className="overflow-x-auto pb-8 scrollbar-hide">
            <div className="flex gap-8 min-w-max px-4">
              {useCases.map((useCase, index) => (
                <div
                  key={index}
                  className={`w-80 bg-gradient-to-br from-gray-50 to-white rounded-2xl p-8 shadow-lg hover:shadow-2xl transition-all duration-300 border border-gray-100 hover:border-[#F6C445] flex-shrink-0 ${
                    visibleSections.has('use-cases') ? 'animate-fade-in-up' : 'opacity-0'
                  }`}
                  style={{ animationDelay: `${index * 100}ms` }}
                >
                  <div className="w-20 h-20 bg-gradient-to-br from-[#0A2540] to-[#1a3a5a] rounded-2xl flex items-center justify-center text-[#F6C445] mb-6">
                    {useCase.icon}
                  </div>
                  <h3 className="text-2xl font-bold text-[#0A2540] mb-3">{useCase.title}</h3>
                  <p className="text-gray-600 leading-relaxed">{useCase.description}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section id="testimonials" className="py-20 bg-gradient-to-b from-gray-50 to-white">
        <div className="container mx-auto px-4">
          <div
            className={`text-center mb-16 ${visibleSections.has('testimonials') ? 'animate-fade-in-up' : 'opacity-0'}`}
          >
            <h2 className="text-4xl md:text-5xl font-bold text-[#0A2540] mb-4">What Legal Professionals Say</h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Join hundreds of satisfied legal professionals worldwide
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8 max-w-6xl mx-auto">
            {testimonials.map((testimonial, index) => (
              <div
                key={index}
                className={`bg-white rounded-2xl p-8 shadow-lg hover:shadow-2xl transition-all border border-gray-100 ${
                  visibleSections.has('testimonials') ? 'animate-fade-in-up' : 'opacity-0'
                }`}
                style={{ animationDelay: `${index * 100}ms` }}
              >
                <div className="flex items-center gap-1 mb-4">
                  {[...Array(testimonial.rating)].map((_, i) => (
                    <Star key={i} className="w-5 h-5 fill-[#F6C445] text-[#F6C445]" />
                  ))}
                </div>
                <p className="text-gray-700 leading-relaxed mb-6 italic">"{testimonial.quote}"</p>
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-full bg-gradient-to-br from-[#F6C445] to-[#d4a83a] flex items-center justify-center text-[#0A2540] font-bold text-xl">
                    {testimonial.name.split(' ')[1][0]}
                  </div>
                  <div>
                    <p className="font-bold text-[#0A2540]">{testimonial.name}</p>
                    <p className="text-sm text-gray-600">{testimonial.designation}</p>
                    <p className="text-sm text-gray-500">{testimonial.location}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="faq" className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className={`text-center mb-16 ${visibleSections.has('faq') ? 'animate-fade-in-up' : 'opacity-0'}`}>
            <h2 className="text-4xl md:text-5xl font-bold text-[#0A2540] mb-4">Frequently Asked Questions</h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">Everything you need to know about LegalMind AI</p>
          </div>

          <div className="max-w-3xl mx-auto space-y-4">
            {faqs.map((faq, index) => (
              <div
                key={index}
                className={`bg-white rounded-xl shadow-lg border border-gray-100 overflow-hidden ${
                  visibleSections.has('faq') ? 'animate-fade-in-up' : 'opacity-0'
                }`}
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <button
                  onClick={() => setActiveFaq(activeFaq === index ? null : index)}
                  className="w-full flex items-center justify-between p-6 text-left hover:bg-gray-50 transition-colors"
                >
                  <span className="text-lg font-semibold text-[#0A2540] pr-4">{faq.question}</span>
                  <ChevronDown
                    className={`w-6 h-6 text-[#F6C445] flex-shrink-0 transition-transform ${
                      activeFaq === index ? 'rotate-180' : ''
                    }`}
                  />
                </button>
                {activeFaq === index && (
                  <div className="px-6 pb-6 text-gray-600 leading-relaxed animate-fade-in">{faq.answer}</div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="cta" className="py-20 bg-gradient-to-br from-[#0A2540] to-[#1a3a5a] relative overflow-hidden">
        <div
          className="absolute inset-0 opacity-10"
          style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23F6C445' fill-opacity='0.4'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
          }}
        />

        <div className="container mx-auto px-4 text-center relative z-10">
          <div className={visibleSections.has('cta') ? 'animate-fade-in-up' : 'opacity-0'}>
            <div className="inline-block bg-[#F6C445] bg-opacity-20 border border-[#F6C445] rounded-full px-6 py-2 mb-8">
              <span className="text-[#F6C445] font-semibold">🎉 Free Beta Access Available</span>
            </div>

            <h2 className="text-4xl md:text-6xl font-bold text-white mb-6">
              Ready to Transform Your Legal Research?
            </h2>
            <p className="text-xl text-gray-300 max-w-2xl mx-auto mb-12">
              Join 500+ legal professionals who are already saving hours every day with LegalMind AI
            </p>

            <button className="bg-[#F6C445] text-[#0A2540] px-12 py-5 rounded-lg font-bold text-xl hover:bg-[#f5d068] transition-all transform hover:scale-105 shadow-2xl inline-flex items-center gap-3 group">
              Start Free Trial
              <ArrowRight className="w-6 h-6 group-hover:translate-x-1 transition-transform" />
            </button>

            <p className="text-gray-400 mt-6">No credit card required • 14-day free trial • Cancel anytime</p>
          </div>
        </div>
      </section>

      <footer className="bg-[#0A2540] text-white py-12">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-4 gap-8 mb-8">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <Scale className="w-8 h-8 text-[#F6C445]" />
                <span className="text-xl font-bold">LegalMind AI</span>
              </div>
              <p className="text-gray-400 text-sm">
                Empowering legal professionals worldwide with AI-powered legal research tools for faster, smarter case preparation.
              </p>
            </div>

            <div>
              <h3 className="font-bold mb-4">Product</h3>
              <ul className="space-y-2 text-sm text-gray-400">
                <li>
                  <a href="#features" className="hover:text-[#F6C445] transition-colors">
                    Features
                  </a>
                </li>
                <li>
                  <a href="#demo" className="hover:text-[#F6C445] transition-colors">
                    Demo
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    Pricing
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    Updates
                  </a>
                </li>
              </ul>
            </div>

            <div>
              <h3 className="font-bold mb-4">Company</h3>
              <ul className="space-y-2 text-sm text-gray-400">
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    About Us
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    Contact
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    Careers
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    Blog
                  </a>
                </li>
              </ul>
            </div>

            <div>
              <h3 className="font-bold mb-4">Legal</h3>
              <ul className="space-y-2 text-sm text-gray-400">
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    Privacy Policy
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    Terms of Service
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    Cookie Policy
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-[#F6C445] transition-colors">
                    Compliance
                  </a>
                </li>
              </ul>
            </div>
          </div>

          <div className="border-t border-gray-700 pt-8 flex flex-col md:flex-row items-center justify-between gap-4">
            <p className="text-sm text-gray-400">© 2024 LegalMind AI. All rights reserved.</p>
            <div className="flex items-center gap-4">
              <a href="#" className="text-gray-400 hover:text-[#F6C445] transition-colors">
                <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M24 4.557c-.883.392-1.832.656-2.828.775 1.017-.609 1.798-1.574 2.165-2.724-.951.564-2.005.974-3.127 1.195-.897-.957-2.178-1.555-3.594-1.555-3.179 0-5.515 2.966-4.797 6.045-4.091-.205-7.719-2.165-10.148-5.144-1.29 2.213-.669 5.108 1.523 6.574-.806-.026-1.566-.247-2.229-.616-.054 2.281 1.581 4.415 3.949 4.89-.693.188-1.452.232-2.224.084.626 1.956 2.444 3.379 4.6 3.419-2.07 1.623-4.678 2.348-7.29 2.04 2.179 1.397 4.768 2.212 7.548 2.212 9.142 0 14.307-7.721 13.995-14.646.962-.695 1.797-1.562 2.457-2.549z"></path>
                </svg>
              </a>
              <a href="#" className="text-gray-400 hover:text-[#F6C445] transition-colors">
                <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"></path>
                </svg>
              </a>
              <a href="#" className="text-gray-400 hover:text-[#F6C445] transition-colors">
                <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M19 0h-14c-2.761 0-5 2.239-5 5v14c0 2.761 2.239 5 5 5h14c2.762 0 5-2.239 5-5v-14c0-2.761-2.238-5-5-5zm-11 19h-3v-11h3v11zm-1.5-12.268c-.966 0-1.75-.79-1.75-1.764s.784-1.764 1.75-1.764 1.75.79 1.75 1.764-.783 1.764-1.75 1.764zm13.5 12.268h-3v-5.604c0-3.368-4-3.113-4 0v5.604h-3v-11h3v1.765c1.396-2.586 7-2.777 7 2.476v6.759z"></path>
                </svg>
              </a>
            </div>
          </div>
        </div>
      </footer>

      {showBackToTop && (
        <button
          onClick={scrollToTop}
          className="fixed bottom-8 right-8 bg-[#F6C445] text-[#0A2540] w-12 h-12 rounded-full shadow-lg hover:bg-[#f5d068] transition-all transform hover:scale-110 flex items-center justify-center z-50 animate-fade-in"
        >
          <ArrowUp className="w-6 h-6" />
        </button>
      )}
    </div>
  );
}

function App() {
  return (
    <Routes>
      {/* Public routes */}
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />
      <Route path="/pricing" element={<Pricing />} />

      {/* Protected routes */}
      <Route element={<ProtectedRoute />}>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="/voice-intake" element={<VoiceIntakeLayout />}>
          <Route index element={<VoiceIntakePage />} />
          <Route path="analytics" element={<VoiceIntakeAnalytics />} />
        </Route>
        <Route path="/contract-review" element={<ContractReview />} />
      </Route>

      {/* Catch-all redirect */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;
