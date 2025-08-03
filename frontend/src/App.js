import React, { useState, useEffect } from 'react';
import './App.css';
import axios from 'axios';
import { Calendar } from './components/ui/calendar';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Badge } from './components/ui/badge';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';
import { Label } from './components/ui/label';
import { Textarea } from './components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Heart, Calendar as CalendarIcon, User, LogOut, Plus, Trash2, Wallet, TrendingUp, TrendingDown, PiggyBank, ShoppingCart } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [events, setEvents] = useState([]);
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [showEventDialog, setShowEventDialog] = useState(false);
  const [newEvent, setNewEvent] = useState({ title: '', description: '', date: new Date() });

  // Budget states
  const [transactions, setTransactions] = useState([]);
  const [budgetStats, setBudgetStats] = useState({
    total_income: 0,
    total_expenses: 0,
    balance: 0,
    expenses_by_category: {},
    recent_transactions: []
  });
  const [showTransactionDialog, setShowTransactionDialog] = useState(false);
  const [newTransaction, setNewTransaction] = useState({
    title: '',
    amount: '',
    category: '',
    type: 'expense',
    date: new Date().toISOString().slice(0, 16),
    description: ''
  });

  // Auth forms state
  const [authMode, setAuthMode] = useState('login');
  const [authForm, setAuthForm] = useState({ email: '', password: '', name: '' });

  const categories = [
    { value: 'restaurant', label: '🍽️ Restaurant', emoji: '🍽️' },
    { value: 'courses', label: '🛒 Courses', emoji: '🛒' },
    { value: 'transport', label: '🚗 Transport', emoji: '🚗' },
    { value: 'divertissement', label: '🎬 Divertissement', emoji: '🎬' },
    { value: 'sante', label: '💊 Santé', emoji: '💊' },
    { value: 'logement', label: '🏠 Logement', emoji: '🏠' },
    { value: 'vetements', label: '👕 Vêtements', emoji: '👕' },
    { value: 'cadeaux', label: '🎁 Cadeaux', emoji: '🎁' },
    { value: 'autre', label: '💫 Autre', emoji: '💫' }
  ];

  useEffect(() => {
    checkAuth();
  }, []);

  useEffect(() => {
    if (user) {
      fetchEvents();
      fetchTransactions();
      fetchBudgetStats();
    }
  }, [user]);

  const checkAuth = async () => {
    const token = localStorage.getItem('token');
    if (token) {
      try {
        const response = await axios.get(`${API}/auth/me`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        setUser(response.data);
      } catch (error) {
        localStorage.removeItem('token');
      }
    }
    setIsLoading(false);
  };

  const handleAuth = async (e) => {
    e.preventDefault();
    try {
      const endpoint = authMode === 'login' ? 'login' : 'register';
      const response = await axios.post(`${API}/auth/${endpoint}`, authForm);
      
      localStorage.setItem('token', response.data.access_token);
      setUser(response.data.user);
      setAuthForm({ email: '', password: '', name: '' });
    } catch (error) {
      alert(error.response?.data?.detail || 'Authentication failed');
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    setUser(null);
    setEvents([]);
  };

  const fetchEvents = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get(`${API}/events`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setEvents(response.data);
    } catch (error) {
      console.error('Failed to fetch events:', error);
    }
  };

  const fetchTransactions = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get(`${API}/transactions`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setTransactions(response.data);
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
    }
  };

  const fetchBudgetStats = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get(`${API}/budget/stats`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setBudgetStats(response.data);
    } catch (error) {
      console.error('Failed to fetch budget stats:', error);
    }
  };

  const createEvent = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem('token');
      await axios.post(`${API}/events`, newEvent, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      setNewEvent({ title: '', description: '', date: new Date() });
      setShowEventDialog(false);
      fetchEvents();
    } catch (error) {
      alert('Failed to create event');
    }
  };

  const deleteEvent = async (eventId) => {
    try {
      const token = localStorage.getItem('token');
      await axios.delete(`${API}/events/${eventId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      fetchEvents();
    } catch (error) {
      alert('Failed to delete event');
    }
  };

  const createTransaction = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem('token');
      await axios.post(`${API}/transactions`, {
        ...newTransaction,
        amount: parseFloat(newTransaction.amount)
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      setNewTransaction({
        title: '',
        amount: '',
        category: '',
        type: 'expense',
        date: new Date().toISOString().slice(0, 16),
        description: ''
      });
      setShowTransactionDialog(false);
      fetchTransactions();
      fetchBudgetStats();
    } catch (error) {
      alert('Failed to create transaction');
    }
  };

  const deleteTransaction = async (transactionId) => {
    try {
      const token = localStorage.getItem('token');
      await axios.delete(`${API}/transactions/${transactionId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      fetchTransactions();
      fetchBudgetStats();
    } catch (error) {
      alert('Failed to delete transaction');
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-pink-50 via-purple-50 to-blue-50 flex items-center justify-center">
        <div className="text-2xl text-pink-400 animate-pulse">💕 Chargement...</div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-pink-50 via-purple-50 to-blue-50 flex items-center justify-center p-4">
        <Card className="w-full max-w-md border-0 shadow-xl bg-white/80 backdrop-blur-sm">
          <CardHeader className="text-center space-y-4">
            <div className="mx-auto w-16 h-16 bg-gradient-to-r from-pink-400 to-purple-400 rounded-full flex items-center justify-center">
              <Heart className="w-8 h-8 text-white" />
            </div>
            <CardTitle className="text-2xl font-bold bg-gradient-to-r from-pink-500 to-purple-500 bg-clip-text text-transparent">
              Kawaii Couples
            </CardTitle>
            <CardDescription className="text-gray-600">
              Votre app adorable pour gérer votre vie à deux 💕
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Tabs value={authMode} onValueChange={setAuthMode} className="w-full">
              <TabsList className="grid w-full grid-cols-2 bg-pink-100">
                <TabsTrigger value="login" className="text-pink-700">Connexion</TabsTrigger>
                <TabsTrigger value="register" className="text-pink-700">Inscription</TabsTrigger>
              </TabsList>
              
              <TabsContent value="login" className="space-y-4 mt-6">
                <form onSubmit={handleAuth} className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="email">Email</Label>
                    <Input
                      id="email"
                      type="email"
                      placeholder="votre@email.com"
                      value={authForm.email}
                      onChange={(e) => setAuthForm({...authForm, email: e.target.value})}
                      className="border-pink-200 focus:border-pink-400"
                      required
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="password">Mot de passe</Label>
                    <Input
                      id="password"
                      type="password"
                      placeholder="••••••••"
                      value={authForm.password}
                      onChange={(e) => setAuthForm({...authForm, password: e.target.value})}
                      className="border-pink-200 focus:border-pink-400"
                      required
                    />
                  </div>
                  <Button type="submit" className="w-full bg-gradient-to-r from-pink-400 to-purple-400 hover:from-pink-500 hover:to-purple-500 text-white font-medium py-2 rounded-lg transition-all duration-200">
                    Se connecter 💕
                  </Button>
                </form>
              </TabsContent>
              
              <TabsContent value="register" className="space-y-4 mt-6">
                <form onSubmit={handleAuth} className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="name">Nom</Label>
                    <Input
                      id="name"
                      type="text"
                      placeholder="Votre nom"
                      value={authForm.name}
                      onChange={(e) => setAuthForm({...authForm, name: e.target.value})}
                      className="border-pink-200 focus:border-pink-400"
                      required
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="email">Email</Label>
                    <Input
                      id="email"
                      type="email"
                      placeholder="votre@email.com"
                      value={authForm.email}
                      onChange={(e) => setAuthForm({...authForm, email: e.target.value})}
                      className="border-pink-200 focus:border-pink-400"
                      required
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="password">Mot de passe</Label>
                    <Input
                      id="password"
                      type="password"
                      placeholder="••••••••"
                      value={authForm.password}
                      onChange={(e) => setAuthForm({...authForm, password: e.target.value})}
                      className="border-pink-200 focus:border-pink-400"
                      required
                    />
                  </div>
                  <Button type="submit" className="w-full bg-gradient-to-r from-pink-400 to-purple-400 hover:from-pink-500 hover:to-purple-500 text-white font-medium py-2 rounded-lg transition-all duration-200">
                    S'inscrire 💖
                  </Button>
                </form>
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>
    );
  }

  const todayEvents = events.filter(event => {
    const eventDate = new Date(event.date);
    const today = new Date();
    return eventDate.toDateString() === today.toDateString();
  });

  const selectedDateEvents = events.filter(event => {
    const eventDate = new Date(event.date);
    return eventDate.toDateString() === selectedDate.toDateString();
  });

  return (
    <div className="min-h-screen bg-gradient-to-br from-pink-50 via-purple-50 to-blue-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-pink-100 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-r from-pink-400 to-purple-400 rounded-full flex items-center justify-center">
                <Heart className="w-5 h-5 text-white" />
              </div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-pink-500 to-purple-500 bg-clip-text text-transparent">
                Kawaii Couples
              </h1>
            </div>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <User className="w-4 h-4 text-pink-500" />
                <span className="text-gray-700 font-medium">{user.name}</span>
              </div>
              <Button onClick={logout} variant="ghost" size="sm" className="text-pink-500 hover:text-pink-700 hover:bg-pink-50">
                <LogOut className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Welcome Card */}
          <div className="lg:col-span-3">
            <Card className="border-0 shadow-lg bg-gradient-to-r from-pink-100 to-purple-100 overflow-hidden">
              <CardContent className="p-8">
                <div className="text-center">
                  <h2 className="text-3xl font-bold text-gray-800 mb-2">
                    Bonjour {user.name}! 💕
                  </h2>
                  <p className="text-gray-600 text-lg">
                    Bienvenue dans votre espace couple kawaii
                  </p>
                  {todayEvents.length > 0 && (
                    <div className="mt-4">
                      <Badge className="bg-pink-200 text-pink-800 px-3 py-1">
                        {todayEvents.length} événement{todayEvents.length > 1 ? 's' : ''} aujourd'hui
                      </Badge>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Calendar Section */}
          <div className="lg:col-span-2">
            <Card className="border-0 shadow-lg bg-white/80 backdrop-blur-sm">
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle className="flex items-center space-x-2 text-gray-800">
                    <CalendarIcon className="w-5 h-5 text-pink-500" />
                    <span>Notre Agenda</span>
                  </CardTitle>
                  <CardDescription>Gérez vos rendez-vous ensemble</CardDescription>
                </div>
                <Dialog open={showEventDialog} onOpenChange={setShowEventDialog}>
                  <DialogTrigger asChild>
                    <Button className="bg-gradient-to-r from-pink-400 to-purple-400 hover:from-pink-500 hover:to-purple-500 text-white">
                      <Plus className="w-4 h-4 mr-2" />
                      Ajouter
                    </Button>
                  </DialogTrigger>
                  <DialogContent className="bg-white/95 backdrop-blur-sm">
                    <DialogHeader>
                      <DialogTitle className="text-pink-700">Nouvel Événement</DialogTitle>
                      <DialogDescription>
                        Créez un nouveau rendez-vous pour vous deux
                      </DialogDescription>
                    </DialogHeader>
                    <form onSubmit={createEvent} className="space-y-4">
                      <div className="space-y-2">
                        <Label htmlFor="title">Titre</Label>
                        <Input
                          id="title"
                          placeholder="Dîner romantique 💕"
                          value={newEvent.title}
                          onChange={(e) => setNewEvent({...newEvent, title: e.target.value})}
                          className="border-pink-200 focus:border-pink-400"
                          required
                        />
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="description">Description</Label>
                        <Textarea
                          id="description"
                          placeholder="Détails de l'événement..."
                          value={newEvent.description}
                          onChange={(e) => setNewEvent({...newEvent, description: e.target.value})}
                          className="border-pink-200 focus:border-pink-400"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="date">Date et heure</Label>
                        <Input
                          id="date"
                          type="datetime-local"
                          value={newEvent.date instanceof Date ? newEvent.date.toISOString().slice(0, 16) : newEvent.date}
                          onChange={(e) => setNewEvent({...newEvent, date: e.target.value})}
                          className="border-pink-200 focus:border-pink-400"
                          required
                        />
                      </div>
                      <Button type="submit" className="w-full bg-gradient-to-r from-pink-400 to-purple-400 hover:from-pink-500 hover:to-purple-500 text-white">
                        Créer l'événement 💕
                      </Button>
                    </form>
                  </DialogContent>
                </Dialog>
              </CardHeader>
              <CardContent>
                <Calendar
                  mode="single"
                  selected={selectedDate}
                  onSelect={setSelectedDate}
                  className="rounded-md border-pink-200"
                />
              </CardContent>
            </Card>
          </div>

          {/* Events List */}
          <div className="space-y-4">
            <Card className="border-0 shadow-lg bg-white/80 backdrop-blur-sm">
              <CardHeader>
                <CardTitle className="text-gray-800">
                  Événements du {selectedDate.toLocaleDateString('fr-FR')}
                </CardTitle>
              </CardHeader>
              <CardContent>
                {selectedDateEvents.length === 0 ? (
                  <p className="text-gray-500 text-center py-8">
                    Aucun événement ce jour-là 🌸
                  </p>
                ) : (
                  <div className="space-y-3">
                    {selectedDateEvents.map((event) => (
                      <div key={event.id} className="p-4 bg-gradient-to-r from-pink-50 to-purple-50 rounded-lg border border-pink-100">
                        <div className="flex justify-between items-start">
                          <div className="flex-1">
                            <h4 className="font-semibold text-gray-800 mb-1">{event.title}</h4>
                            {event.description && (
                              <p className="text-gray-600 text-sm mb-2">{event.description}</p>
                            )}
                            <p className="text-pink-600 text-sm">
                              {new Date(event.date).toLocaleTimeString('fr-FR', { 
                                hour: '2-digit', 
                                minute: '2-digit' 
                              })}
                            </p>
                          </div>
                          <Button
                            onClick={() => deleteEvent(event.id)}
                            variant="ghost"
                            size="sm"
                            className="text-pink-500 hover:text-pink-700 hover:bg-pink-100"
                          >
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Quick Stats */}
            <Card className="border-0 shadow-lg bg-gradient-to-r from-purple-100 to-pink-100">
              <CardContent className="p-6 text-center">
                <h3 className="font-semibold text-gray-800 mb-2">Statistiques 📊</h3>
                <p className="text-2xl font-bold text-purple-600 mb-1">{events.length}</p>
                <p className="text-gray-600 text-sm">Événements créés</p>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;