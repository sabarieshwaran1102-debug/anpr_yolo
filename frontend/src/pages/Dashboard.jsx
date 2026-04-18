import { useState, useEffect } from 'react'
import { Camera, CheckCircle2, MapPin, TrendingUp, RefreshCw } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { getStats } from '../services/api'
import LoadingSpinner from '../components/LoadingSpinner'
import toast from 'react-hot-toast'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  
  const fetchStats = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await getStats()
      setStats(data)
    } catch (err) {
      setError('Failed to load dashboard stats')
      toast.error('Backend server may be offline')
    } finally {
      setLoading(false)
    }
  }
  
  useEffect(() => {
    fetchStats()
  }, [])
  
  if (loading) {
    return <LoadingSpinner message="Loading Dashboard" subMessage="Fetching statistics..." />
  }
  
  if (error) {
    return (
      <div className="p-8">
        <div className="card border-red-500/30 bg-red-500/10">
          <h2 className="text-red-400 font-semibold mb-2">Connection Error</h2>
          <p className="text-slate-300 mb-4">{error}</p>
          <button onClick={fetchStats} className="btn-primary">
            <RefreshCw className="w-4 h-4" />
            Retry
          </button>
        </div>
      </div>
    )
  }
  
  const validCount = stats.recent_detections?.filter(d => d.plate_number).length || 0
  const topState = stats.top_states?.[0]?.state || 'N/A'
  
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold text-white mb-8">Dashboard</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="label">Total Detections</p>
              <p className="text-3xl font-bold text-white">{stats.total_detections}</p>
            </div>
            <Camera className="w-8 h-8 text-blue-500" />
          </div>
        </div>
        
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="label">Valid Plates</p>
              <p className="text-3xl font-bold text-white">{validCount}</p>
            </div>
            <CheckCircle2 className="w-8 h-8 text-green-500" />
          </div>
        </div>
        
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="label">States Covered</p>
              <p className="text-3xl font-bold text-white">{stats.top_states?.length || 0}</p>
            </div>
            <MapPin className="w-8 h-8 text-purple-500" />
          </div>
        </div>
        
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="label">Top State</p>
              <p className="text-xl font-bold text-white">{topState}</p>
            </div>
            <TrendingUp className="w-8 h-8 text-orange-500" />
          </div>
        </div>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="card">
          <h2 className="text-xl font-semibold text-white mb-4">Top States</h2>
          {stats.top_states?.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={stats.top_states}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="state" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155' }}
                  labelStyle={{ color: '#f1f5f9' }}
                />
                <Bar dataKey="count" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-slate-400 text-center py-8">No data available</p>
          )}
        </div>
        
        <div className="card">
          <h2 className="text-xl font-semibold text-white mb-4">Recent Detections</h2>
          {stats.recent_detections?.length > 0 ? (
            <div className="space-y-3">
              {stats.recent_detections.map((detection, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-slate-800 rounded-lg">
                  <div>
                    <span className="plate-badge text-sm">{detection.plate_number}</span>
                    <div className="flex items-center gap-2 mt-1">
                      <span className="tag tag-state">{detection.state}</span>
                      <span className="text-xs text-slate-400">{detection.district}</span>
                    </div>
                  </div>
                  <span className="text-xs text-slate-500">
                    {new Date(detection.timestamp).toLocaleTimeString()}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-slate-400 text-center py-8">No recent detections</p>
          )}
        </div>
      </div>
    </div>
  )
}
