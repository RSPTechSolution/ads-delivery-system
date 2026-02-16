import React, { useState, useEffect } from 'react';
import GlassCard from '../components/GlassCard';
import {
    LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
    BarChart, Bar, Cell
} from 'recharts';
import { Activity, AlertOctagon, Server, Shield, CloudLightning } from 'lucide-react';
import axios from 'axios';

const SystemHealthDashboard = () => {
    const [integrityData, setIntegrityData] = useState(null);
    const [latencyData, setLatencyData] = useState(null);
    const [rejectionData, setRejectionData] = useState([]);
    const [loading, setLoading] = useState(true);

    // Mock real-time data update simulation
    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 5000); // Poll every 5 seconds for "real-time" feel
        return () => clearInterval(interval);
    }, []);

    const fetchData = async () => {
        try {
            const [integrityRes, latencyRes, rejectionsRes] = await Promise.all([
                axios.get('http://localhost:8000/reports/system/integrity'),
                axios.get('http://localhost:8000/reports/system/latency'),
                axios.get('http://localhost:8000/reports/system/rejections')
            ]);
            setIntegrityData(integrityRes.data);
            setLatencyData(latencyRes.data);
            setRejectionData(rejectionsRes.data);
            setLoading(false);
        } catch (error) {
            console.error("Error fetching system health data:", error);
        }
    };

    if (loading) return <div className="min-h-screen bg-black text-green-500 p-8 flex items-center justify-center font-mono">INITIALIZING SYSTEM MONITOR...</div>;

    return (
        <div className="min-h-screen bg-black text-green-400 p-6 font-mono selection:bg-green-900 selection:text-white">
            <header className="mb-8 flex justify-between items-end border-b border-green-900/50 pb-4">
                <div>
                    <h1 className="text-2xl font-bold flex items-center gap-3 uppercase tracking-widest">
                        <Shield className="w-6 h-6 animate-pulse" />
                        System Health & Integrity
                    </h1>
                    <p className="text-xs text-green-600 mt-1">ENGINEERING CONTROL // LEVEL 4 ACCESS</p>
                </div>
                <div className="text-right">
                    <p className="text-xs text-green-700">STATUS: ONLINE</p>
                    <p className="text-xs text-green-700">UPTIME: 99.99%</p>
                </div>
            </header>

            {/* Critical Alerts Row */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">

                {/* Empty Slot Rate - CRITICAL */}
                <div className={`p-4 border-2 rounded-lg ${integrityData.empty_slot_rate > 0 ? 'border-red-500 bg-red-900/10 animate-pulse' : 'border-green-800 bg-green-900/5'}`}>
                    <h3 className="text-xs font-bold uppercase tracking-wider mb-2 flex items-center gap-2">
                        <AlertOctagon className={`w-4 h-4 ${integrityData.empty_slot_rate > 0 ? 'text-red-500' : 'text-green-600'}`} />
                        Empty Slot Rate
                    </h3>
                    <p className={`text-3xl font-bold ${integrityData.empty_slot_rate > 0 ? 'text-red-500' : 'text-green-500'}`}>
                        {integrityData.empty_slot_rate}%
                    </p>
                    <p className="text-xs text-green-700 mt-1">TARGET: 0.0%</p>
                </div>

                {/* Repeat Override Rate */}
                <div className="p-4 border border-green-800 rounded-lg bg-green-900/5">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-green-600 mb-2 flex items-center gap-2">
                        <Activity className="w-4 h-4" />
                        Repeat Override
                    </h3>
                    <div className="flex items-end gap-2">
                        <p className={`text-3xl font-bold ${integrityData.repeat_override_rate > 15 ? 'text-yellow-500' : 'text-green-500'}`}>
                            {integrityData.repeat_override_rate}%
                        </p>
                        <span className="text-xs text-green-700 mb-1">({integrityData.forced_repeats} events)</span>
                    </div>
                    <p className="text-xs text-green-700 mt-1">THRESHOLD: &lt;15%</p>
                </div>

                {/* Latency P99 */}
                <div className="p-4 border border-green-800 rounded-lg bg-green-900/5">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-green-600 mb-2 flex items-center gap-2">
                        <CloudLightning className="w-4 h-4" />
                        API Latency (P99)
                    </h3>
                    <p className={`text-3xl font-bold ${latencyData.api_p99 > 100 ? 'text-yellow-500' : 'text-green-500'}`}>
                        {latencyData.api_p99}ms
                    </p>
                    <p className="text-xs text-green-700 mt-1">SLA: &lt;150ms</p>
                </div>

                {/* Error Rate */}
                <div className="p-4 border border-green-800 rounded-lg bg-green-900/5">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-green-600 mb-2 flex items-center gap-2">
                        <Server className="w-4 h-4" />
                        Error Rate
                    </h3>
                    <p className={`text-3xl font-bold ${latencyData.error_rate > 1 ? 'text-red-500' : 'text-green-500'}`}>
                        {latencyData.error_rate}%
                    </p>
                    <p className="text-xs text-green-700 mt-1">NOMINAL: &lt;0.1%</p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Latency Breakdown Chart */}
                <div className="lg:col-span-2 p-6 border border-green-800 rounded-lg bg-green-900/5">
                    <h2 className="text-sm font-bold uppercase tracking-wider text-green-500 mb-6 border-b border-green-900 pb-2">
                        Latency Distribution (Real-time Simulation)
                    </h2>
                    <div className="h-64">
                        {/* Mocking historical data for the chart by just using key points */}
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={[
                                { name: 'DB P95', value: latencyData.db_p95 },
                                { name: 'Redis P95', value: latencyData.redis_p95 },
                                { name: 'API P50', value: latencyData.api_p50 },
                                { name: 'API P95', value: latencyData.api_p95 },
                                { name: 'API P99', value: latencyData.api_p99 },
                            ]}>
                                <CartesianGrid strokeDasharray="3 3" stroke="#064e3b" vertical={false} />
                                <XAxis dataKey="name" stroke="#065f46" tick={{ fill: '#065f46', fontSize: 12 }} />
                                <YAxis stroke="#065f46" tick={{ fill: '#065f46', fontSize: 12 }} />
                                <Tooltip
                                    contentStyle={{ backgroundColor: '#000', borderColor: '#064e3b', color: '#4ade80' }}
                                    itemStyle={{ color: '#4ade80' }}
                                    cursor={{ fill: '#064e3b', opacity: 0.2 }}
                                />
                                <Bar dataKey="value" fill="#22c55e" radius={[2, 2, 0, 0]} barSize={40} />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                {/* Eligibility Rejections */}
                <div className="p-6 border border-green-800 rounded-lg bg-green-900/5">
                    <h2 className="text-sm font-bold uppercase tracking-wider text-green-500 mb-6 border-b border-green-900 pb-2">
                        Rejection Reasons
                    </h2>
                    <ul className="space-y-3">
                        {rejectionData.map((item, idx) => (
                            <li key={idx} className="flex justify-between items-center group">
                                <span className="text-green-700 text-sm group-hover:text-green-400 transition-colors uppercase font-medium">
                                    {item.reason}
                                </span>
                                <div className="flex items-center gap-3">
                                    <div className="w-24 h-1 bg-green-900/30 rounded-full overflow-hidden">
                                        <div className="h-full bg-green-600" style={{ width: `${Math.min(item.count, 100)}%` }}></div>
                                    </div>
                                    <span className="text-green-400 font-mono text-sm">{item.count}</span>
                                </div>
                            </li>
                        ))}
                    </ul>
                </div>
            </div>

            <div className="mt-8 text-center border-t border-green-900/30 pt-4">
                <p className="text-[10px] text-green-900 uppercase">
                    CONFIDENTIAL // INTERNAL USE ONLY // SYSTEM INTEGRITY MONITOR v4.0.1
                </p>
            </div>
        </div>
    );
};

export default SystemHealthDashboard;
