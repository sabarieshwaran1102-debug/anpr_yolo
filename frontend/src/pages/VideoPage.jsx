import { useState, useCallback } from 'react'
import { Film, Upload, Loader2, Settings } from 'lucide-react'
import { uploadVideo } from '../services/api'
import LoadingSpinner from '../components/LoadingSpinner'
import toast from 'react-hot-toast'

export default function VideoPage() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [frameSkip, setFrameSkip] = useState(5)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [processing, setProcessing] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  
  const handleFileSelect = useCallback((file) => {
    setSelectedFile(file)
    setResult(null)
    setError(null)
    setUploadProgress(0)
  }, [])
  
  const handleUpload = async () => {
    if (!selectedFile) return
    
    setProcessing(true)
    setError(null)
    setUploadProgress(0)
    
    try {
      const data = await uploadVideo(selectedFile, frameSkip, (progress) => {
        setUploadProgress(progress)
      })
      setResult(data)
      toast.success(`Found ${data.total_unique_plates} unique plates`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Video processing failed')
      toast.error('Video processing failed')
    } finally {
      setProcessing(false)
      setUploadProgress(0)
    }
  }
  
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold text-white mb-8">Detect Video</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="space-y-6">
          <div>
            <h2 className="text-xl font-semibold text-white mb-4">Upload Video</h2>
            <div className="border-2 border-dashed border-slate-600 rounded-xl p-8 text-center">
              <input
                type="file"
                accept="video/mp4,video/avi,video/mov,video/mkv"
                onChange={(e) => e.target.files[0] && handleFileSelect(e.target.files[0])}
                className="hidden"
                id="video-upload"
              />
              <label htmlFor="video-upload" className="cursor-pointer">
                {selectedFile ? (
                  <div className="space-y-2">
                    <Film className="w-12 h-12 mx-auto text-blue-500" />
                    <p className="text-white font-medium">{selectedFile.name}</p>
                    <p className="text-slate-400 text-sm">
                      {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                    </p>
                  </div>
                ) : (
                  <div className="space-y-2">
                    <Upload className="w-12 h-12 mx-auto text-slate-400" />
                    <p className="text-slate-300 font-medium">Click to browse video</p>
                    <p className="text-slate-500 text-sm">
                      MP4, AVI, MOV, MKV supported
                    </p>
                  </div>
                )}
              </label>
            </div>
          </div>
          
          <div>
            <div className="flex items-center gap-2 mb-2">
              <Settings className="w-4 h-4 text-slate-400" />
              <label className="text-sm font-medium text-slate-300">
                Frame Skip: Every {frameSkip}th frame
              </label>
            </div>
            <input
              type="range"
              min="1"
              max="30"
              value={frameSkip}
              onChange={(e) => setFrameSkip(parseInt(e.target.value))}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-slate-500 mt-1">
              <span>Every frame</span>
              <span>Every 30th frame</span>
            </div>
          </div>
          
          {uploadProgress > 0 && (
            <div>
              <div className="flex justify-between text-sm text-slate-300 mb-1">
                <span>Uploading...</span>
                <span>{uploadProgress}%</span>
              </div>
              <div className="w-full bg-slate-700 rounded-full h-2">
                <div 
                  className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${uploadProgress}%` }}
                ></div>
              </div>
            </div>
          )}
          
          <button
            onClick={handleUpload}
            disabled={!selectedFile || processing}
            className="btn-primary w-full"
          >
            {processing ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Film className="w-4 h-4" />
                Start Processing
              </>
            )}
          </button>
        </div>
        
        <div className="space-y-6">
          {processing && (
            <LoadingSpinner 
              message="Processing Video" 
              subMessage="Analyzing frames for license plates..."
            />
          )}
          
          {error && (
            <div className="card border-red-500/30 bg-red-500/10">
              <h3 className="text-red-400 font-semibold mb-2">Error</h3>
              <p className="text-slate-300">{error}</p>
            </div>
          )}
          
          {result && !processing && (
            <div>
              <div className="card mb-6">
                <h3 className="text-lg font-semibold text-white mb-4">Processing Summary</h3>
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-slate-800 rounded-lg p-3">
                    <p className="label mb-1">Unique Plates</p>
                    <p className="text-2xl font-bold text-green-400">{result.total_unique_plates}</p>
                  </div>
                  <div className="bg-slate-800 rounded-lg p-3">
                    <p className="label mb-1">Processing Time</p>
                    <p className="text-2xl font-bold text-blue-400">{result.processing_time_seconds}s</p>
                  </div>
                </div>
                <div className="mt-3">
                  <p className="text-sm text-slate-400">
                    <strong>Frames analyzed:</strong> {result.frames_analyzed}
                  </p>
                </div>
              </div>
              
              <div>
                <h3 className="text-lg font-semibold text-white mb-4">Detected Plates</h3>
                {result.plates_found.length > 0 ? (
                  <div className="space-y-3">
                    {result.plates_found.map((plate, index) => (
                      <div key={index} className="card border-l-4 border-green-500">
                        <div className="flex items-center justify-between">
                          <div>
                            <span className="plate-badge">{plate.plate}</span>
                            <div className="flex items-center gap-2 mt-2">
                              <span className="tag tag-state">{plate.state}</span>
                              <span className="text-xs text-slate-400">{plate.district}</span>
                              <span className="text-xs text-slate-500">
                                Frame {plate.frame_number}
                              </span>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-slate-400 text-center py-8">No plates detected</p>
                )}
              </div>
            </div>
          )}
          
          {!selectedFile && !processing && (
            <div className="card text-center py-12">
              <Film className="w-16 h-16 mx-auto mb-4 text-slate-600" />
              <p className="text-slate-400">Select a video to start processing</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
