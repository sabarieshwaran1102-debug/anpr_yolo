import { useState, useEffect } from 'react'
import { Search, Trash2, RefreshCw } from 'lucide-react'
import { getHistory, deleteDetection } from '../services/api'
import toast from 'react-hot-toast'

export default function HistoryPage() {
  const [detections, setDetections] = useState([])
  const [loading, setLoading] = useState(true)
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(0)
  const [plateFilter, setPlateFilter] = useState('')
  const [stateFilter, setStateFilter] = useState('')
  const pageSize = 20
  
  const fetchHistory = async () => {
    try {
      setLoading(true)
      const data = await getHistory({
        limit: pageSize,
        offset: page * pageSize,
        plate: plateFilter,
        state: stateFilter
      })
      setDetections(data.detections)
      setTotal(data.total)
    } catch (err) {
      toast.error('Failed to load history')
    } finally {
      setLoading(false)
    }
  }
  
  useEffect(() => {
    fetchHistory()
  }, [page, plateFilter, stateFilter])
  
  const handleDelete = async (id) => {
    if (confirm('Are you sure you want to delete this detection?')) {
      try {
        await deleteDetection(id)
        toast.success('Detection deleted')
        fetchHistory()
      } catch (err) {
        toast.error('Failed to delete detection')
      }
    }
  }
  
  const handleSearch = () => {
    setPage(0)
    fetchHistory()
  }
  
  const totalPages = Math.ceil(total / pageSize)
  
  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-white">History</h1>
        <button onClick={fetchHistory} className="btn-secondary">
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        <div className="relative">
          <Search className="absolute left-3 top-3 w-4 h-4 text-slate-400" />
          <input
            type="text"
            placeholder="Filter by plate number..."
            value={plateFilter}
            onChange={(e) => setPlateFilter(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
            className="input pl-10 w-full"
          />
        </div>
        <div className="relative">
          <Search className="absolute left-3 top-3 w-4 h-4 text-slate-400" />
          <input
            type="text"
            placeholder="Filter by state..."
            value={stateFilter}
            onChange={(e) => setStateFilter(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
            className="input pl-10 w-full"
          />
        </div>
      </div>
      
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-slate-700">
                <th className="text-left p-4 text-sm font-semibold text-slate-400">ID</th>
                <th className="text-left p-4 text-sm font-semibold text-slate-400">Plate Number</th>
                <th className="text-left p-4 text-sm font-semibold text-slate-400">State</th>
                <th className="text-left p-4 text-sm font-semibold text-slate-400">District</th>
                <th className="text-left p-4 text-sm font-semibold text-slate-400">Source</th>
                <th className="text-left p-4 text-sm font-semibold text-slate-400">Timestamp</th>
                <th className="text-left p-4 text-sm font-semibold text-slate-400">Action</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <tr key={i} className="border-b border-slate-800">
                    <td className="p-4"><div className="skeleton h-4 w-8"></div></td>
                    <td className="p-4"><div className="skeleton h-4 w-24"></div></td>
                    <td className="p-4"><div className="skeleton h-4 w-20"></div></td>
                    <td className="p-4"><div className="skeleton h-4 w-32"></div></td>
                    <td className="p-4"><div className="skeleton h-4 w-16"></div></td>
                    <td className="p-4"><div className="skeleton h-4 w-28"></div></td>
                    <td className="p-4"><div className="skeleton h-8 w-16"></div></td>
                  </tr>
                ))
              ) : detections.length > 0 ? (
                detections.map((detection) => (
                  <tr key={detection.id} className="border-b border-slate-800 hover:bg-slate-800/50">
                    <td className="p-4 text-slate-300">#{detection.id}</td>
                    <td className="p-4">
                      <span className="plate-badge text-sm">{detection.plate_number}</span>
                    </td>
                    <td className="p-4">
                      <span className="tag tag-state">{detection.state}</span>
                    </td>
                    <td className="p-4 text-slate-300 text-sm">{detection.district}</td>
                    <td className="p-4">
                      <span className={`tag ${
                        detection.source_type === 'video' ? 'bg-purple-500/20 text-purple-400 border-purple-500/30' : 'bg-blue-500/20 text-blue-400 border-blue-500/30'
                      }`}>
                        {detection.source_type}
                      </span>
                    </td>
                    <td className="p-4 text-slate-300 text-sm">
                      {new Date(detection.timestamp).toLocaleString()}
                    </td>
                    <td className="p-4">
                      <button
                        onClick={() => handleDelete(detection.id)}
                        className="btn-danger text-xs"
                      >
                        <Trash2 className="w-3 h-3" />
                        Delete
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="7" className="p-8 text-center text-slate-400">
                    No detection records found
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
        
        {!loading && totalPages > 1 && (
          <div className="flex justify-between items-center p-4 border-t border-slate-700">
            <div className="text-sm text-slate-400">
              Showing {page * pageSize + 1} to {Math.min((page + 1) * pageSize, total)} of {total} results
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setPage(Math.max(0, page - 1))}
                disabled={page === 0}
                className="btn-secondary text-sm disabled:opacity-50"
              >
                Previous
              </button>
              <span className="text-sm text-slate-400 px-3 py-2">
                Page {page + 1} of {totalPages}
              </span>
              <button
                onClick={() => setPage(Math.min(totalPages - 1, page + 1))}
                disabled={page === totalPages - 1}
                className="btn-secondary text-sm disabled:opacity-50"
              >
                Next
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
