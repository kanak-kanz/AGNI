import React, { useEffect, useState } from 'react';
import { getPatterns, getWeeklyHistory } from '../api';
import { Line } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js';
import { Sparkles, AlertTriangle, Clock } from 'lucide-react';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

const PatternInsights = ({ refreshTrigger }) => {
    const [patterns, setPatterns] = useState(null);
    const [history, setHistory] = useState([]);

    useEffect(() => {
        const fetchData = async () => {
            const p = await getPatterns();
            setPatterns(p);
            const h = await getWeeklyHistory();
            setHistory(h);
        };
        fetchData();
    }, [refreshTrigger]);

    if (!patterns) return null;

    // Chart Data
    const chartData = {
        labels: history.map(h => new Date(h.date).toLocaleDateString(undefined, { weekday: 'short' })),
        datasets: [
            {
                label: 'Score',
                data: history.map(h => h.score),
                borderColor: '#f97316',
                backgroundColor: 'rgba(249, 115, 22, 0.1)',
                tension: 0.4,
                borderWidth: 3,
                pointBackgroundColor: '#f97316',
                pointBorderColor: '#1e293b',
                pointBorderWidth: 4,
                pointRadius: 6,
                fill: true
            }
        ]
    };

    const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false },
            tooltip: {
                backgroundColor: 'rgba(15, 23, 42, 0.9)',
                titleColor: '#f8fafc',
                bodyColor: '#cbd5e1',
                padding: 10,
                cornerRadius: 8,
                displayColors: false
            }
        },
        scales: {
            y: {
                grid: { color: 'rgba(255, 255, 255, 0.05)' },
                ticks: { color: '#64748b' },
                border: { display: false }
            },
            x: {
                grid: { display: false },
                ticks: { color: '#64748b' },
                border: { display: false }
            }
        }
    };

    return (
        <div className="space-y-6">
            {/* Weekly Trend */}
            <div className="glass-panel p-6 rounded-3xl shadow-xl">
                <div className="flex items-center justify-between mb-6">
                    <h3 className="text-sm font-bold text-slate-400 uppercase tracking-widest flex items-center gap-2">
                        <Sparkles size={16} className="text-orange-500" />
                        Weekly Rhythm
                    </h3>
                    <span className="text-xs font-medium px-3 py-1 bg-white/5 rounded-full text-slate-400 border border-white/5">Last 7 Days</span>
                </div>

                <div className="h-60 w-full">
                    {history.length > 1 ? (
                        <Line options={chartOptions} data={chartData} />
                    ) : (
                        <div className="h-full flex flex-col items-center justify-center text-slate-500 gap-2">
                            <Clock size={24} className="opacity-50" />
                            <span className="text-sm">Not enough data points yet</span>
                        </div>
                    )}
                </div>
            </div>

            {/* Lists */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

                {/* Problem Foods */}
                <div className="glass-panel p-6 rounded-3xl shadow-xl border-t-4 border-t-red-500/50">
                    <h3 className="text-red-400 font-bold mb-6 flex items-center gap-2 text-sm uppercase tracking-wider">
                        <AlertTriangle size={16} /> Gut Irritants
                    </h3>
                    {patterns.problem_foods && patterns.problem_foods.length > 0 ? (
                        <ul className="space-y-3">
                            {patterns.problem_foods.slice(0, 3).map((f, i) => (
                                <li key={i} className="flex justify-between items-center bg-red-500/10 p-3 rounded-xl border border-red-500/20">
                                    <span className="text-red-200 font-medium text-sm">{f.food_items}</span>
                                    <span className="text-red-500 text-xs font-black bg-red-500/10 px-2 py-1 rounded-lg">
                                        avg: {Math.round(f.avg_score)}
                                    </span>
                                </li>
                            ))}
                        </ul>
                    ) : (
                        <div className="text-center py-8">
                            <p className="text-slate-500 text-sm italic">System Optimal. No irritants detected.</p>
                        </div>
                    )}
                </div>

                {/* Timing Analysis */}
                <div className="glass-panel p-6 rounded-3xl shadow-xl border-t-4 border-t-blue-500/50">
                    <h3 className="text-blue-400 font-bold mb-6 flex items-center gap-2 text-sm uppercase tracking-wider">
                        <Clock size={16} /> Chrono-Analysis
                    </h3>
                    {patterns.timing_stats && Object.keys(patterns.timing_stats).length > 0 ? (
                        <div className="space-y-4">
                            {Object.entries(patterns.timing_stats).map(([timing, stats]) => (
                                <div key={timing} className="flex justify-between items-center group">
                                    <span className="text-slate-400 text-sm font-medium group-hover:text-white transition-colors">{timing}</span>
                                    <div className="flex items-center gap-3">
                                        <div className="h-1.5 w-24 bg-white/5 rounded-full overflow-hidden">
                                            <div
                                                className="h-full rounded-full shadow-[0_0_10px_currentColor]"
                                                style={{
                                                    width: `${stats.avg_score}%`,
                                                    backgroundColor: stats.avg_score > 70 ? '#22c55e' : stats.avg_score < 50 ? '#ef4444' : '#f59e0b',
                                                    color: stats.avg_score > 70 ? '#22c55e' : stats.avg_score < 50 ? '#ef4444' : '#f59e0b'
                                                }}
                                            ></div>
                                        </div>
                                        <span className={`text-xs font-mono font-bold ${stats.avg_score > 70 ? 'text-green-500' : stats.avg_score < 50 ? 'text-red-500' : 'text-orange-500'
                                            }`}>
                                            {Math.round(stats.avg_score)}
                                        </span>
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="text-center py-8">
                            <p className="text-slate-500 text-sm italic">Collecting temporal data points...</p>
                        </div>
                    )}
                </div>

            </div>
        </div>
    );
};

export default PatternInsights;
