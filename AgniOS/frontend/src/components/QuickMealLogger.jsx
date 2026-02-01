import React, { useState } from 'react';
import { logMeal } from '../api';
import { Circle, CloudRain, Wind, Flame, Plus, X, Search } from 'lucide-react';
import clsx from 'clsx';

const FOOD_OPTIONS = [
    'Dal', 'Rice', 'Roti', 'Sabzi', 'Salad', 'Curd',
    'Idli', 'Dosa', 'Upma', 'Poha',
    'Biryani', 'Pizza', 'Burger', 'Sandwich',
    'Tea', 'Coffee', 'Milk', 'Fruits'
];

const QuickMealLogger = ({ onLogComplete }) => {
    const [selectedFoods, setSelectedFoods] = useState([]);
    const [heaviness, setHeaviness] = useState(5);
    const [symptoms, setSymptoms] = useState({
        gas: false,
        bloating: false,
        acidity: false
    });
    const [loading, setLoading] = useState(false);

    const toggleFood = (food) => {
        setSelectedFoods(prev =>
            prev.includes(food) ? prev.filter(f => f !== food) : [...prev, food]
        );
    };

    const getTiming = () => {
        const hour = new Date().getHours();
        if (hour < 11) return 'Breakfast';
        if (hour < 16) return 'Lunch';
        if (hour < 19) return 'Snack';
        if (hour < 22) return 'Dinner';
        return 'Late Night';
    };

    const handleSubmit = async () => {
        if (selectedFoods.length === 0) return alert("Select at least one food");

        setLoading(true);
        const payload = {
            food_items: selectedFoods,
            meal_timing: getTiming(),
            time_since_last_meal_hours: 4,
            symptoms: {
                heaviness: parseInt(heaviness),
                gas: symptoms.gas,
                bloating: symptoms.bloating,
                hunger_timing: "Normal",
                bowel_regularity: "Regular"
            }
        };

        try {
            await logMeal(payload);
            setSelectedFoods([]);
            setSymptoms({ gas: false, bloating: false, acidity: false });
            setHeaviness(5);
            if (onLogComplete) onLogComplete();
        } catch (error) {
            alert("Failed to log meal");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="glass-panel p-6 rounded-3xl shadow-xl relative overflow-hidden backdrop-blur-xl">
            {/* Neon Glow */}
            <div className="absolute top-0 right-0 w-32 h-32 bg-orange-500/20 rounded-full blur-[60px] pointer-events-none"></div>

            <h2 className="text-xl font-bold mb-6 text-white flex items-center gap-2">
                <div className="p-2 bg-orange-500 rounded-lg shadow-lg shadow-orange-500/30">
                    <Flame size={20} className="text-white fill-white" />
                </div>
                Quick Meal Log
            </h2>

            {/* Food Grid */}
            <div className="grid grid-cols-4 gap-2 mb-6 max-h-48 overflow-y-auto pr-2 custom-scrollbar">
                {FOOD_OPTIONS.map(food => (
                    <button
                        key={food}
                        onClick={() => toggleFood(food)}
                        className={clsx(
                            "p-2 text-xs rounded-lg border transition-all duration-300 font-medium",
                            selectedFoods.includes(food)
                                ? "bg-orange-500 text-white border-orange-400 shadow-[0_0_10px_rgba(249,115,22,0.4)]"
                                : "bg-white/5 border-white/10 text-slate-300 hover:bg-white/10 hover:border-white/20"
                        )}
                    >
                        {food}
                    </button>
                ))}
            </div>

            {/* Custom Food Input */}
            <div className="flex gap-2 mb-6 group">
                <div className="relative flex-1">
                    <Search className="absolute left-3 top-2.5 text-slate-500" size={16} />
                    <input
                        type="text"
                        id="custom-food-input"
                        placeholder="Add custom item..."
                        className="w-full pl-10 pr-4 py-2 rounded-xl glass-input text-sm placeholder:text-slate-500"
                        onKeyDown={(e) => {
                            if (e.key === 'Enter') {
                                e.preventDefault();
                                const val = e.target.value.trim();
                                if (val) {
                                    toggleFood(val);
                                    e.target.value = "";
                                }
                            }
                        }}
                    />
                </div>
                <button
                    onClick={() => {
                        const input = document.getElementById('custom-food-input');
                        if (input && input.value.trim()) {
                            toggleFood(input.value.trim());
                            input.value = "";
                        }
                    }}
                    className="bg-white/10 hover:bg-white/20 text-white px-4 rounded-xl transition-all border border-white/10"
                >
                    <Plus size={20} />
                </button>
            </div>

            {/* Selection Tags */}
            {selectedFoods.length > 0 && (
                <div className="mb-6 flex flex-wrap gap-2 p-3 rounded-2xl bg-black/20 border border-white/5">
                    {selectedFoods.map(f => (
                        <span key={f} className="inline-flex items-center gap-1 px-3 py-1 bg-gradient-to-r from-orange-500/20 to-red-500/20 text-orange-200 text-xs font-bold rounded-lg border border-orange-500/30">
                            {f} <button onClick={() => toggleFood(f)} className="hover:text-white ml-1"><X size={12} /></button>
                        </span>
                    ))}
                </div>
            )}

            {/* Feeling Slider */}
            <div className="mb-8 p-4 rounded-2xl bg-white/5 border border-white/5">
                <div className="flex justify-between items-center mb-4">
                    <label className="text-sm font-medium text-slate-300">Heaviness Level</label>
                    <span className="text-sm font-bold text-orange-400 bg-orange-500/10 px-2 py-0.5 rounded border border-orange-500/20">{heaviness}/10</span>
                </div>

                <div className="flex items-center gap-4">
                    <span className="text-xl opacity-50 grayscale">😊</span>
                    <input
                        type="range"
                        min="1" max="10"
                        value={heaviness}
                        onChange={(e) => setHeaviness(e.target.value)}
                        className="w-full h-2 rounded-lg appearance-none cursor-pointer bg-slate-700 accent-orange-500"
                    />
                    <span className="text-xl">😓</span>
                </div>
            </div>

            {/* Symptoms */}
            <div className="flex gap-3 mb-6">
                {[
                    { key: 'gas', label: 'Gas', icon: Wind },
                    { key: 'bloating', label: 'Bloating', icon: CloudRain },
                    { key: 'acidity', label: 'Acidity', icon: Flame }
                ].map(({ key, label, icon: Icon }) => (
                    <button
                        key={key}
                        onClick={() => setSymptoms(prev => ({ ...prev, [key]: !prev[key] }))}
                        className={clsx(
                            "flex-1 py-4 rounded-2xl flex flex-col items-center justify-center gap-2 border transition-all duration-300",
                            symptoms[key]
                                ? "bg-red-500/20 border-red-500/50 text-red-200 shadow-[0_0_15px_rgba(239,68,68,0.2)]"
                                : "bg-white/5 border-white/5 text-slate-400 hover:bg-white/10"
                        )}
                    >
                        <Icon size={20} className={symptoms[key] ? "text-red-400" : "text-slate-500"} />
                        <span className="text-xs font-medium">{label}</span>
                    </button>
                ))}
            </div>

            <button
                onClick={handleSubmit}
                disabled={loading}
                className="w-full bg-gradient-to-r from-orange-600 to-red-600 text-white py-4 rounded-2xl font-bold hover:shadow-[0_0_20px_rgba(249,115,22,0.4)] transition-all transform hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed border border-white/10"
            >
                {loading ? 'Processing Bio-Web...' : 'Log Intake'}
            </button>
        </div>
    );
};

export default QuickMealLogger;
