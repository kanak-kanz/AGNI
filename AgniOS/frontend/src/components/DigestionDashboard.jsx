import React, { useEffect, useState } from 'react';
import { Doughnut } from 'react-chartjs-2';
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js';
import { getScore, getRecommendations } from '../api';
import { Activity, Sparkles, Clock, Flame, Scale, Check, AlertTriangle } from 'lucide-react';

ChartJS.register(ArcElement, Tooltip, Legend);

const DigestionDashboard = ({ refreshTrigger }) => {
    const [scoreData, setScoreData] = useState(null);
    const [recommendation, setRecommendation] = useState(null);

    useEffect(() => {
        const fetchData = async () => {
            const s = await getScore();
            if (s) setScoreData(s);
            if (s) {
                const r = await getRecommendations();
                console.log("Recommendations received:", r);
                setRecommendation(r);
            }
        };
        fetchData();
    }, [refreshTrigger]);

    if (!scoreData) return (
        <div className="glass-panel p-6 rounded-3xl shadow-xl flex flex-col items-center justify-center h-48 animate-pulse text-center">
            <div className="p-4 bg-white/5 rounded-full mb-3">
                <Sparkles className="text-orange-400" size={32} />
            </div>
            <p className="text-slate-300 text-sm">Awaiting Logic Input...</p>
            <p className="text-slate-500 text-xs">Log your intake to initialize algorithms.</p>
        </div>
    );

    const getScoreColor = (s) => s >= 80 ? '#22c55e' : s >= 50 ? '#f59e0b' : '#ef4444';
    const scoreColor = getScoreColor(scoreData.score);

    const chartData = {
        labels: ['Score', 'Remaining'],
        datasets: [
            {
                data: [scoreData.score, 100 - scoreData.score],
                backgroundColor: [scoreColor, 'rgba(255, 255, 255, 0.05)'],
                borderWidth: 0,
                borderRadius: 20,
            },
        ],
    };

    // Helper to render an Insight Card
    const InsightCard = ({ type, data }) => {
        if (!data) return null;

        let Icon = Sparkles;
        let colorClass = "text-slate-400";
        let bgClass = "bg-slate-500/10";
        let title = type;

        if (type === 'timing') {
            Icon = Clock;
            title = 'Timing Optimization';
            colorClass = data.status === 'Attention Needed' ? 'text-red-400' : 'text-blue-400';
            bgClass = data.status === 'Attention Needed' ? 'bg-red-500/10' : 'bg-blue-500/10';
        } else if (type === 'preparation') {
            Icon = Flame;
            title = 'Food Preparation';
            colorClass = data.status === 'Actionable' ? 'text-orange-400' : 'text-green-400';
            bgClass = data.status === 'Actionable' ? 'bg-orange-500/10' : 'bg-green-500/10';
        } else if (type === 'portion') {
            Icon = Scale;
            title = 'Portion Control';
            colorClass = data.status === 'Warning' ? 'text-yellow-400' : 'text-purple-400';
            bgClass = data.status === 'Warning' ? 'bg-yellow-500/10' : 'bg-purple-500/10';
        }

        return (
            <div className="flex gap-4 items-start group p-3 rounded-2xl hover:bg-white/5 transition-colors cursor-default">
                <div className={`p-3 ${bgClass} ${colorClass} rounded-2xl shrink-0 shadow-lg`}>
                    <Icon size={20} />
                </div>
                <div>
                    <div className="flex items-center gap-2 mb-1">
                        <p className="text-[10px] text-slate-500 font-black uppercase tracking-wider">{title}</p>
                        {data.status === 'Actionable' || data.status === 'Attention Needed' || data.status === 'Warning' ? (
                            <span className="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse"></span>
                        ) : null}
                    </div>
                    <p className="text-sm text-slate-200 leading-relaxed max-w-[90%]">{data.msg}</p>
                </div>
            </div>
        );
    };

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8 transform hover:scale-[1.01] transition-transform duration-500">
            {/* Score Card */}
            <div className="glass-panel p-6 rounded-3xl shadow-2xl flex flex-col items-center relative overflow-hidden group">
                {/* Dynamic Glow Background based on score */}
                <div
                    className="absolute top-[-50%] left-[-50%] w-[200%] h-[200%] opacity-20 blur-[80px] transition-all duration-1000"
                    style={{ background: `radial-gradient(circle, ${scoreColor} 0%, transparent 70%)` }}
                ></div>

                <h3 className="text-slate-400 text-xs font-bold uppercase tracking-[0.2em] mb-6 z-10 flex items-center gap-2">
                    <Activity size={14} className="text-orange-400" /> Bio-Rhythm Score
                </h3>

                <div className="w-48 h-48 relative z-10">
                    <div className="absolute inset-0 rounded-full border border-white/5 animate-[spin_10s_linear_infinite]"></div>
                    <div className="absolute inset-2 rounded-full border border-white/5 animate-[spin_15s_linear_infinite_reverse] opacity-50"></div>

                    <Doughnut
                        data={chartData}
                        options={{
                            cutout: '85%',
                            plugins: { legend: { display: false }, tooltip: { enabled: false } },
                            animation: { animateScale: true, animateRotate: true }
                        }}
                    />
                    <div className="absolute inset-0 flex flex-col items-center justify-center">
                        <span className="text-5xl font-black neon-text drop-shadow-2xl" style={{ color: scoreColor }}>
                            {scoreData.score}
                        </span>
                        <span
                            className="text-xs font-bold uppercase tracking-widest mt-1 px-3 py-1 rounded-full border border-white/10 backdrop-blur-md"
                            style={{ color: scoreColor, backgroundColor: `${scoreColor}20` }}
                        >
                            {scoreData.classification}
                        </span>
                    </div>
                </div>
            </div>

            {/* Recommendations Card */}
            <div className="glass-panel p-6 rounded-3xl shadow-xl flex flex-col relative backdrop-blur-md h-[420px]">
                <h3 className="text-slate-400 text-xs font-bold uppercase tracking-[0.2em] mb-4 flex items-center gap-2 relative z-10 shrink-0">
                    <Sparkles size={14} className="text-blue-400" /> Intelligence Feed
                </h3>

                <div className="flex-1 overflow-y-auto pr-2 custom-scrollbar space-y-3 relative z-10 h-[320px]">
                    {recommendation ? (
                        <>
                            {/* If we have specific keys, use them. Fallback to old for backward compat if needed */}
                            {recommendation.timing && <InsightCard type="timing" data={recommendation.timing} />}
                            {recommendation.preparation && <InsightCard type="preparation" data={recommendation.preparation} />}
                            {recommendation.portion && <InsightCard type="portion" data={recommendation.portion} />}

                            {/* Fallback/Legacy Checks if API failed to update structure */}
                            {!recommendation.timing && !recommendation.preparation && !recommendation.portion && (
                                <div className="text-center text-slate-500 text-sm p-4">
                                    Logic Updating... {recommendation.timing_suggestion}
                                </div>
                            )}
                        </>
                    ) : (
                        <div className="flex flex-col items-center justify-center h-full opacity-50">
                            <div className="animate-spin mb-2 w-6 h-6 border-2 border-orange-500 border-t-transparent rounded-full"></div>
                            <p className="text-slate-400 italic text-xs">Calibrating insights...</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default DigestionDashboard;
