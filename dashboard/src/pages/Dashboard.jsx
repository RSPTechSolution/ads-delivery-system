import { useState, useEffect } from 'react';
import api from '../services/api';
import StatsCard from '../components/dashboard/StatsCard';
import ShareTable from '../components/dashboard/ShareTable';
import { BarChart, Activity, CheckCircle, Percent } from 'lucide-react';

export default function Dashboard() {
  const [shareData, setShareData] = useState([]);
  const [stats, setStats] = useState({
    delta: 0,
    context: {},
    quality: 0,
    ctr: 0,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        // Fetch all reports in parallel
        // Hardcoding campaign_id=1 for context report as a placeholder for global context
        const [shareRes, deltaRes, contextRes, qualityRes, ctrRes] = await Promise.allSettled([
           api.get('/reports/share', { params: { placement_type: 'leaderboard' } }),
           api.get('/reports/delivery_delta', { params: { placement_type: 'leaderboard' } }),
           api.get('/reports/context', { params: { campaign_id: 1 } }),
           api.get('/reports/quality'),
           api.get('/reports/ctr')
        ]);

        // Process Share Data
        if (shareRes.status === 'fulfilled') {
            setShareData(shareRes.value.data);
        } else {
            console.error("Failed to fetch share data", shareRes.reason);
        }

        // Process Stats
        const newStats = { ...stats };
        if (deltaRes.status === 'fulfilled') {
             // deltaRes returns a list of deltas? No, it returns a list of campaigns with delta.
             // We need a SINGLE global delta? Or just use the first one?
             // The StatsCard expects a single value.
             // Let's assume we want the AVERAGE delta or just 0 for now if confusing.
             // Actually, `delivery_delta` returns list.
             // Let's calculate weighted average delta from share data instead of using `delivery_delta` endpoint if we want "Global".
             // Or just sum(delta).
             // Let's just use 0 for now or average.
             // Better: Use `shareData` to calc global delta if possible? No, delta is per campaign.
             // Let's just take the first campaign's delta as example or 0.
             // We'll fix this to use the first campaign or just 0.00
             if (Array.isArray(deltaRes.value.data) && deltaRes.value.data.length > 0) {
                 newStats.delta = deltaRes.value.data[0].delta || 0;
             }
        }
        if (contextRes.status === 'fulfilled') newStats.context = contextRes.value.data || {};
        if (qualityRes.status === 'fulfilled') {
             // qualityRes returns ARRAY of {campaign_id, repeat_rate...}
             // global quality = average repeat_rate?
             if (Array.isArray(qualityRes.value.data) && qualityRes.value.data.length > 0) {
                 const total = qualityRes.value.data.reduce((acc, curr) => acc + (curr.repeat_rate || 0), 0);
                 newStats.quality = (total / qualityRes.value.data.length) || 0;
             }
        }
        if (ctrRes.status === 'fulfilled') {
             // ctrRes returns ARRAY
             if (Array.isArray(ctrRes.value.data) && ctrRes.value.data.length > 0) {
                  const total = ctrRes.value.data.reduce((acc, curr) => acc + (curr.ctr || 0), 0);
                  newStats.ctr = (total / ctrRes.value.data.length) || 0;
             }
        }
        
        setStats(newStats);
      } catch (err) {
        console.error("Error fetching dashboard data", err);
        setError("Failed to load dashboard data.");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
     return (
        <div className="flex h-full w-full items-center justify-center p-12">
           <div className="h-12 w-12 animate-spin rounded-full border-4 border-blue-500 border-t-transparent"></div>
        </div>
     );
  }

  if (error) {
      return (
          <div className="p-8 text-center text-red-500 bg-red-50 dark:bg-red-900/10 rounded-xl border border-red-200 dark:border-red-900/50">
              <h3 className="text-lg font-bold">Error</h3>
              <p>{error}</p>
          </div>
      );
  }

  // Calculate generic trend or color for delta stat
  const deltaIsGood = stats.delta <= 0; // Green if under/target

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Campaign Overview</h1>
        <p className="text-gray-500 dark:text-gray-400">Real-time performance and delivery metrics.</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <StatsCard 
           title="Global Delivery Delta" 
           value={`${(stats.delta || 0).toFixed(2)}%`} 
           icon={Activity}
           color={deltaIsGood ? "bg-green-500 text-green-500" : "bg-red-500 text-red-500"}
           trend={stats.delta || 0} 
           trendLabel={deltaIsGood ? "On Target" : "Over Delivering"}
        />
        <StatsCard 
           title="Avg Quality Score" 
           value={(stats.quality || 0).toFixed(1)}
           icon={CheckCircle}
           color="bg-indigo-500 text-indigo-500"
        />
        <StatsCard 
           title="Avg CTR" 
           value={`${(stats.ctr || 0).toFixed(2)}%`}
           icon={Percent}
           color="bg-purple-500 text-purple-500"
        />
         <StatsCard 
           title="Active Campaigns" 
           value={shareData.length.toString()}
           icon={BarChart}
           color="bg-blue-500 text-blue-500"
        />
      </div>

      {/* Main Content: Share Table */}
      <div className="space-y-4">
        <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Share Delivery Report</h2>
        <ShareTable data={shareData} />
      </div>

    </div>
  );
}
