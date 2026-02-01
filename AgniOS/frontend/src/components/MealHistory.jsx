import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getFullHistory } from '../api';
import { Calendar, Clock, ArrowLeft, ArrowUpRight } from 'lucide-react';

const MealHistory = () => {
    const [history, setHistory] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        getFullHistory().then(data => {
            setHistory(data);
            setLoading(false);
        });
    }, []);

    if (loading) return (
        <div className="p-12 text-center">
            <div className="animate-spin w-8 h-8 border-2 border-orange-500 border-t-transparent rounded-full mx-auto mb-4"></div>
            <span className="text-slate-500 text-sm tracking-widest uppercase">Retrieving Archives...</span>
        </div>
    );

    return (
        <div className="space-y-6 animate-fade-in-up">
            <div className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-4">
                    <Link to="/" className="p-3 bg-white/5 rounded-full hover:bg-white/10 text-slate-400 hover:text-white transition-all border border-white/5">
                        <ArrowLeft size={20} />
                    </Link>
                    <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                        <Calendar className="text-orange-500" /> Intake Log
                    </h2>
                </div>
                <div className="text-xs font-mono text-slate-500 bg-black/20 px-3 py-1 rounded-full border border-white/5">
                    TOTAL RECORDS: {history.length}
                </div>
            </div>

            <div className="space-y-4">
                {history.length === 0 ? (
                    <div className="glass-panel p-12 rounded-3xl text-center">
                        <p className="text-slate-500 mb-2">No records found in the bio-database.</p>
                        <Link to="/" className="text-orange-400 hover:text-orange-300 text-sm font-bold flex items-center justify-center gap-1">
                            Start Logging <ArrowUpRight size={14} />
                        </Link>
                    </div>
                ) : (
                    history.map(meal => (
                        <div key={meal.id} className="glass-panel p-5 rounded-2xl flex justify-between items-center group hover:bg-white/5 transition-colors border-l-4 border-l-transparent hover:border-l-orange-500">
                            <div>
                                <p className="font-bold text-slate-200 text-lg mb-1 group-hover:text-white transition-colors">
                                    {meal.food_items.join(', ')}
                                </p>
                                <div className="flex items-center gap-4 text-xs font-mono text-slate-500">
                                    <span className="flex items-center gap-1.5 bg-black/20 px-2 py-1 rounded-md">
                                        <Calendar size={12} /> {new Date(meal.date).toLocaleDateString()}
                                    </span>
                                    <span className="flex items-center gap-1.5 bg-black/20 px-2 py-1 rounded-md">
                                        <Clock size={12} /> {meal.meal_timing}
                                    </span>
                                </div>
                            </div>

                            <div className="flex flex-col items-end">
                                <span className={`text-2xl font-black ${meal.score >= 80 ? 'text-green-400 drop-shadow-[0_0_8px_rgba(34,197,94,0.3)]' :
                                        meal.score >= 50 ? 'text-orange-400 drop-shadow-[0_0_8px_rgba(249,115,22,0.3)]' :
                                            'text-red-400 drop-shadow-[0_0_8px_rgba(239,68,68,0.3)]'
                                    }`}>
                                    {meal.score}
                                </span>
                                <span className="text-[10px] font-bold uppercase tracking-widest text-slate-500 bg-white/5 px-2 py-0.5 rounded-full mt-1">
                                    {meal.classification}
                                </span>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
};

export default MealHistory;
