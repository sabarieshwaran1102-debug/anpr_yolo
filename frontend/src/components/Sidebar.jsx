import { NavLink } from 'react-router-dom'
import { BarChart2, Camera, Film, History, CheckCircle } from 'lucide-react'

export default function Sidebar() {
  return (
    <aside className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col">
      <div className="p-6 border-b border-slate-800">
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <Camera className="w-7 h-7 text-blue-500" />
          ANPR System
        </h1>
        <p className="text-xs text-slate-400 mt-1">Indian Vehicle Recognition</p>
      </div>
      
      <nav className="flex-1 p-4 space-y-1">
        <NavLink to="/" className="nav-link">
          <BarChart2 className="w-4 h-4" />
          Dashboard
        </NavLink>
        <NavLink to="/detect" className="nav-link">
          <Camera className="w-4 h-4" />
          Detect Image
        </NavLink>
        <NavLink to="/video" className="nav-link">
          <Film className="w-4 h-4" />
          Detect Video
        </NavLink>
        <NavLink to="/history" className="nav-link">
          <History className="w-4 h-4" />
          History
        </NavLink>
      </nav>
      
      <div className="p-4 border-t border-slate-800">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-slate-400">YOLOv8 + PaddleOCR</span>
          <div className="flex items-center gap-1">
            <CheckCircle className="w-3 h-3 text-green-500" />
            <span className="text-xs text-green-500 font-medium">System Online</span>
          </div>
        </div>
      </div>
    </aside>
  )
}
