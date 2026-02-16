import React, { useState, useEffect } from 'react';
import GlassCard from '../components/GlassCard';
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from 'recharts';
import { TrendingUp, AlertCircle, Layers } from 'lucide-react';
import axios from 'axios';

const SalesDashboard = () => {
    const [placementType, setPlacementType] = useState('leaderboard');
    const [exposureData, setExposureData] = useState([]);
    const [inventoryData, setInventoryData] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchData();
    }, [placementType]);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [exposureRes, inventoryRes] = await Promise.all([
                axios.get(`http://localhost:8000/reports/sales/exposure?placement_type=${placementType}`),
                axios.get(`http://localhost:8000/reports/sales/inventory`)
            ]);
            setExposureData(exposureRes.data);
            setInventoryData(inventoryRes.data);
        } catch (error) {
            console.error("Error fetching sales data:", error);
        } finally {
            setLoading(false);
        }
    };

    const getPressureColor = (level) => {
        switch (level) {
            case 'High': return 'text-red-400 bg-red-400/10 border-red-400/20';
            case 'Medium': return 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20';
            default: return 'text-green-400 bg-green-400/10 border-green-400/20';
        }
    };

    return (
        <div className="min-h-screen bg-slate-900 text-white p-8 font-sans">
            <header className="mb-8 flex justify-between items-center">
                <div>
                    <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-500">
                        Commercial Operations
                    </h1>
                    <p className="text-slate-400 mt-2">Sales & Inventory Intelligence</p>
                </div>
                <div className="flex gap-4">
                    <select
                        value={placementType}
                        onChange={(e) => setPlacementType(e.target.value)}
                        className="bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    >
                        <option value="leaderboard">Leaderboard</option>
                        <option value="bigbox">BigBox</option>
                        <option value="superbigbox">SuperBigBox</option>
                    </select>
                </div>
            </header>

            {/* Inventory Pressure Cards */}
            <h2 className="text-xl font-semibold mb-4 text-slate-300 flex items-center gap-2">
                <Layers className="w-5 h-5" /> Inventory Pressure
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                {inventoryData.map((item) => (
                    <GlassCard key={item.placement_type} className="relative overflow-hidden group">
                        <div className={`absolute top-0 right-0 p-2 text-xs font-bold uppercase tracking-wider border rounded-bl-lg ${getPressureColor(item.pressure_level)}`}>
                            {item.pressure_level} Pressure
                        </div>
                        <h3 className="text-lg font-medium text-slate-200 capitalize">{item.placement_type}</h3>
                        <div className="mt-4 flex justify-between items-end">
                            <div>
                                <p className="text-3xl font-bold text-white">{item.active_campaigns}</p>
                                <p className="text-sm text-slate-400">Active Campaigns</p>
                            </div>
                            <div className="text-right">
                                <p className="text-2xl font-bold text-slate-300">{item.total_promised_share}%</p>
                                <p className="text-sm text-slate-400">Sold Share</p>
                            </div>
                        </div>
                        <div className="mt-4 w-full bg-slate-700 h-1.5 rounded-full overflow-hidden">
                            <div
                                className={`h-full ${item.pressure_level === 'High' ? 'bg-red-500' : (item.pressure_level === 'Medium' ? 'bg-yellow-500' : 'bg-green-500')}`}
                                style={{ width: `${Math.min(item.total_promised_share, 100)}%` }}
                            ></div>
                        </div>
                    </GlassCard>
                ))}
            </div>

            {/* Exposure Summary Table */}
            <GlassCard>
                <div className="flex items-center justify-between mb-6">
                    <h2 className="text-xl font-semibold flex items-center gap-2">
                        <TrendingUp className="w-5 h-5 text-emerald-400" />
                        Exposure Summary
                    </h2>
                    <p className="text-sm text-slate-400 italic">
                        * Delivery based on share of impressions, not performance.
                    </p>
                </div>

                <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                        <thead>
                            <tr className="text-slate-400 border-b border-slate-700">
                                <th className="p-4">Campaign</th>
                                <th className="p-4">Contexts</th>
                                <th className="p-4">Platforms</th>
                                <th className="p-4">Promised Share</th>
                                <th className="p-4">Delivered Share</th>
                                <th className="p-4">Total Impressions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {exposureData.map((campaign) => (
                                <tr
                                    key={campaign.campaign_id}
                                    className="border-b border-slate-800 hover:bg-white/5 transition-colors"
                                >
                                    <td className="p-4 font-medium">{campaign.campaign_name}</td>
                                    <td className="p-4 text-slate-300">{campaign.context_count}</td>
                                    <td className="p-4 text-slate-300">{campaign.platform_count}</td>
                                    <td className="p-4 text-slate-300">{campaign.promised_share}%</td>
                                    <td className="p-4 font-bold text-emerald-400">{campaign.delivered_share}%</td>
                                    <td className="p-4 text-slate-300">{campaign.total_impressions.toLocaleString()}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </GlassCard>
        </div>
    );
};

export default SalesDashboard;
