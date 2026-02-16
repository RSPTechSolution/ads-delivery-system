import React, { useState, useEffect } from 'react';
import GlassCard from '../components/GlassCard';
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
    LineChart, Line
} from 'recharts';
import { AlertTriangle, CheckCircle, Info } from 'lucide-react';
import axios from 'axios';

const InternalDashboard = () => {
    const [placementType, setPlacementType] = useState('leaderboard');
    const [windowDays, setWindowDays] = useState(7);
    const [shareData, setShareData] = useState([]);
    const [pacingData, setPacingData] = useState([]);
    const [deliveryData, setDeliveryData] = useState([]);
    const [selectedCampaign, setSelectedCampaign] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchShareData();
    }, [placementType, windowDays]);

    useEffect(() => {
        if (selectedCampaign) {
            fetchPacingData(selectedCampaign);
            fetchDeliveryData(selectedCampaign);
        }
    }, [selectedCampaign]);

    const fetchShareData = async () => {
        setLoading(true);
        try {
            // In a real app, this URL should be configurable
            const response = await axios.get(`http://localhost:8000/reports/share?placement_type=${placementType}&window_days=${windowDays}`);
            setShareData(response.data);
            if (response.data.length > 0 && !selectedCampaign) {
                setSelectedCampaign(response.data[0].campaign_id);
            }
        } catch (error) {
            console.error("Error fetching share data:", error);
        } finally {
            setLoading(false);
        }
    };

    const fetchPacingData = async (campaignId) => {
        try {
            const response = await axios.get(`http://localhost:8000/reports/pacing?campaign_id=${campaignId}`);
            setPacingData(response.data);
        } catch (error) {
            console.error("Error fetching pacing data:", error);
        }
    }

    const fetchDeliveryData = async (campaignId) => {
        try {
            const response = await axios.get(`http://localhost:8000/reports/context?campaign_id=${campaignId}`);
            // Transform for stacked bar if needed, or just standard bar for now since API returns context list
            setDeliveryData(response.data);
        } catch (error) {
            console.error("Error fetching delivery data:", error);
        }
    }

    const getDeltaColor = (delta) => {
        if (Math.abs(delta) <= 3) return 'text-green-400';
        return delta < 0 ? 'text-red-400' : 'text-blue-400';
    };

    return (
        <div className="min-h-screen bg-slate-900 text-white p-8 font-sans">
            <header className="mb-8 flex justify-between items-center">
                <div>
                    <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-500">
                        Internal Operations Dashboard
                    </h1>
                    <p className="text-slate-400 mt-2">Engineering & Product Visibility</p>
                </div>
                <div className="flex gap-4">
                    <select
                        value={placementType}
                        onChange={(e) => setPlacementType(e.target.value)}
                        className="bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                        <option value="leaderboard">Leaderboard</option>
                        <option value="bigbox">BigBox</option>
                        <option value="superbigbox">SuperBigBox</option>
                    </select>
                    <select
                        value={windowDays}
                        onChange={(e) => setWindowDays(Number(e.target.value))}
                        className="bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                        <option value={7}>Last 7 Days</option>
                        <option value={30}>Last 30 Days</option>
                    </select>
                </div>
            </header>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
                {/* Share Enforcement Panel */}
                <GlassCard className="col-span-1 lg:col-span-2">
                    <div className="flex items-center justify-between mb-6">
                        <h2 className="text-xl font-semibold flex items-center gap-2">
                            <Info className="w-5 h-5 text-blue-400" />
                            Share Enforcement (Fairness)
                        </h2>
                        <div className="flex items-center gap-2 text-sm text-slate-400">
                            <span className="w-3 h-3 rounded-full bg-red-400"></span> Under-delivered
                            <span className="w-3 h-3 rounded-full bg-blue-400"></span> Over-delivered
                        </div>
                    </div>

                    <div className="overflow-x-auto">
                        <table className="w-full text-left border-collapse">
                            <thead>
                                <tr className="text-slate-400 border-b border-slate-700">
                                    <th className="p-4">Campaign</th>
                                    <th className="p-4">Target %</th>
                                    <th className="p-4">Actual %</th>
                                    <th className="p-4">Delta</th>
                                    <th className="p-4">Impressions</th>
                                    <th className="p-4">Status</th>
                                </tr>
                            </thead>
                            <tbody>
                                {shareData.map((campaign) => (
                                    <tr
                                        key={campaign.campaign_id}
                                        className={`border-b border-slate-800 hover:bg-white/5 cursor-pointer transition-colors ${selectedCampaign === campaign.campaign_id ? 'bg-white/10' : ''}`}
                                        onClick={() => setSelectedCampaign(campaign.campaign_id)}
                                    >
                                        <td className="p-4 font-medium">{campaign.campaign_name}</td>
                                        <td className="p-4 text-slate-300">{campaign.promised_share}%</td>
                                        <td className="p-4 font-bold">{campaign.delivered_share}%</td>
                                        <td className={`p-4 font-bold ${getDeltaColor(campaign.delta)}`}>
                                            {campaign.delta > 0 ? '+' : ''}{campaign.delta}%
                                        </td>
                                        <td className="p-4 text-slate-300">{campaign.impressions.toLocaleString()}</td>
                                        <td className="p-4">
                                            {Math.abs(campaign.delta) > 3 ? (
                                                <span className="flex items-center gap-1 text-yellow-400 text-sm">
                                                    <AlertTriangle className="w-4 h-4" /> Review
                                                </span>
                                            ) : (
                                                <span className="flex items-center gap-1 text-green-400 text-sm">
                                                    <CheckCircle className="w-4 h-4" /> Healthy
                                                </span>
                                            )}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </GlassCard>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Pacing Velocity Monitor */}
                <GlassCard>
                    <h2 className="text-xl font-semibold mb-6">Pacing Velocity Monitor</h2>
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart data={pacingData}>
                                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                                <XAxis dataKey="date" stroke="#94a3b8" />
                                <YAxis stroke="#94a3b8" />
                                <Tooltip
                                    contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', color: '#f8fafc' }}
                                    itemStyle={{ color: '#f8fafc' }}
                                />
                                <Line type="monotone" dataKey="impressions" stroke="#8b5cf6" strokeWidth={2} dot={false} />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                    <p className="text-sm text-slate-400 mt-4 text-center">
                        Daily impression trend for selected campaign.
                    </p>
                </GlassCard>

                {/* Delivery Distribution */}
                <GlassCard>
                    <h2 className="text-xl font-semibold mb-6">Delivery Distribution (Top Contexts)</h2>
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={deliveryData} layout="vertical">
                                <CartesianGrid strokeDasharray="3 3" stroke="#334155" horizontal={true} vertical={false} />
                                <XAxis type="number" stroke="#94a3b8" />
                                <YAxis
                                    dataKey="context_id"
                                    type="category"
                                    stroke="#94a3b8"
                                    width={100}
                                    tick={{ fontSize: 12 }}
                                />
                                <Tooltip
                                    cursor={{ fill: '#334155', opacity: 0.4 }}
                                    contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', color: '#f8fafc' }}
                                />
                                <Bar dataKey="impressions" fill="#3b82f6" radius={[0, 4, 4, 0]} barSize={20} />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                    <p className="text-sm text-slate-400 mt-4 text-center">
                        Top contexts where ads were served (Campaign: {selectedCampaign}).
                    </p>
                </GlassCard>
            </div>
        </div>
    );
};

export default InternalDashboard;
