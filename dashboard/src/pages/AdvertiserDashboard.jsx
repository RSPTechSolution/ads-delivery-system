import React, { useState, useEffect } from 'react';
import GlassCard from '../components/GlassCard';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip as RechartsTooltip } from 'recharts';
import { Target, MapPin, Zap, ExternalLink } from 'lucide-react';
import axios from 'axios';

const AdvertiserDashboard = () => {
    // Hardcoded advertiser ID for demo purposes, in real app would come from auth context
    const [advertiserId] = useState(1);
    const [campaigns, setCampaigns] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchData();
    }, [advertiserId]);

    const fetchData = async () => {
        setLoading(true);
        try {
            const response = await axios.get(`http://localhost:8000/reports/advertiser/summary?advertiser_id=${advertiserId}`);
            setCampaigns(response.data);
        } catch (error) {
            console.error("Error fetching advertiser data:", error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-slate-50 text-slate-900 font-sans p-8">
            <header className="mb-10 max-w-6xl mx-auto">
                <h1 className="text-3xl font-bold text-indigo-900">Advertiser Portal</h1>
                <p className="text-slate-500 mt-2">Campaign Performance & Delivery Insights</p>
            </header>

            <main className="max-w-6xl mx-auto space-y-12">
                {campaigns.map((campaign, idx) => (
                    <div key={idx} className="space-y-6">
                        <div className="flex items-center gap-4 border-b border-slate-200 pb-4">
                            <h2 className="text-2xl font-semibold text-slate-800">{campaign.campaign_name}</h2>
                            <span className="px-3 py-1 bg-green-100 text-green-800 text-xs font-bold rounded-full uppercase">Active</span>
                        </div>


                        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                            {/* Section 1: Delivery */}
                            <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 flex flex-col items-center text-center">
                                <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wide mb-4 flex items-center gap-2">
                                    <Target className="w-4 h-4" /> Delivery Status
                                </h3>
                                <div className="relative w-48 h-48">
                                    {/* Placeholder for progress ring - Recharts is a bit heavy for a simple ring, using CSS/SVG might be cleaner but sticking to library */}
                                    <ResponsiveContainer width="100%" height="100%">
                                        <PieChart>
                                            <Pie
                                                data={[{ value: 75 }, { value: 25 }]} // Mock progress
                                                innerRadius={60}
                                                outerRadius={80}
                                                startAngle={90}
                                                endAngle={-270}
                                                dataKey="value"
                                            >
                                                <Cell fill="#4f46e5" />
                                                <Cell fill="#e2e8f0" />
                                            </Pie>
                                        </PieChart>
                                    </ResponsiveContainer>
                                    <div className="absolute inset-0 flex flex-col items-center justify-center">
                                        <span className="text-3xl font-bold text-slate-800">On Track</span>
                                        <span className="text-sm text-slate-500">{campaign.impressions.toLocaleString()} Imps</span>
                                    </div>
                                </div>
                                <p className="mt-4 text-sm text-slate-600">
                                    You are receiving your promised share of <strong>{campaign.target_share}%</strong>.
                                </p>
                            </div>

                            {/* Section 2: Where Ads Appeared */}
                            <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
                                <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wide mb-6 flex items-center gap-2">
                                    <MapPin className="w-4 h-4" /> Top Contexts
                                </h3>
                                <ul className="space-y-4">
                                    {campaign.top_contexts.map((ctx, i) => (
                                        <li key={i} className="flex items-center justify-between group">
                                            <span className="text-slate-700 font-medium truncate max-w-[180px]" title={ctx.context}>
                                                {ctx.context}
                                            </span>
                                            <span className="text-sm text-slate-400 bg-slate-100 px-2 py-1 rounded">
                                                {ctx.impressions} imps
                                            </span>
                                        </li>
                                    ))}
                                </ul>
                                <button className="mt-6 text-indigo-600 text-sm font-medium hover:text-indigo-800 flex items-center gap-1">
                                    View full report <ExternalLink className="w-3 h-3" />
                                </button>
                            </div>

                            {/* Section 3: Engagement Insights */}
                            <div className="bg-indigo-50 rounded-2xl border border-indigo-100 p-6">
                                <h3 className="text-sm font-bold text-indigo-400 uppercase tracking-wide mb-6 flex items-center gap-2">
                                    <Zap className="w-4 h-4" /> Engagement Insights
                                </h3>
                                <div className="space-y-6">
                                    <div>
                                        <p className="text-4xl font-bold text-indigo-900">{campaign.ctr}%</p>
                                        <p className="text-sm text-indigo-700">Click-Through Rate</p>
                                    </div>
                                    <div>
                                        <p className="text-2xl font-bold text-indigo-900">{campaign.clicks}</p>
                                        <p className="text-sm text-indigo-700">Total Clicks</p>
                                    </div>
                                    <div className="pt-4 border-t border-indigo-200">
                                        <p className="text-xs text-indigo-500 italic">
                                            Engagement metrics are provided for learning purposes and do not affect delivery guarantees.
                                        </p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                ))}

                {campaigns.length === 0 && !loading && (
                    <div className="text-center py-20 bg-white rounded-3xl border border-dashed border-slate-300">
                        <p className="text-slate-500 text-lg">No active campaigns found for this advertiser account.</p>
                    </div>
                )}
            </main>
        </div>
    );
};

export default AdvertiserDashboard;
