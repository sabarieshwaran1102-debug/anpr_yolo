import { useState, useCallback } from 'react'
import { Camera, Loader2 } from 'lucide-react'
import { detectPlate } from '../services/api'
import ImageDropzone from '../components/ImageDropzone'
import PlateCard from '../components/PlateCard'
import LoadingSpinner from '../components/LoadingSpinner'
import ProcessingSteps from '../components/ProcessingSteps'
import toast from 'react-hot-toast'

export default function DetectPage() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  
  const handleFileSelect = useCallback((file) => {
    setSelectedFile(file)
    const reader = new FileReader()
    reader.onload = (e) => setPreview(e.target.result)
    reader.readAsDataURL(file)
    setResult(null)
    setError(null)
  }, [])
  
  const handleClear = useCallback(() => {
    setSelectedFile(null)
    setPreview(null)
    setResult(null)
    setError(null)
  }, [])
  
  const handleDetect = async () => {
    if (!selectedFile) return
    
    setLoading(true)
    setError(null)
    
    try {
      const data = await detectPlate(selectedFile)
      setResult(data)
      toast.success(`Detected ${data.valid_count} valid plate(s)`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Detection failed')
      toast.error('Detection failed')
    } finally {
      setLoading(false)
    }
  }
  
  const pipelineSteps = [
    'Loading YOLOv8 model...',
    'Detecting plate regions...',
    'Preprocessing images...',
    'Running OCR recognition...',
    'Validating plate numbers...',
    'Looking up RTO database...'
  ]
  
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold text-white mb-8">Detect Image</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="space-y-6">
          <div>
            <h2 className="text-xl font-semibold text-white mb-4">Upload Image</h2>
            <ImageDropzone 
              onFileSelect={handleFileSelect}
              preview={preview}
              onClear={handleClear}
            />
          </div>
          
          <button
            onClick={handleDetect}
            disabled={!selectedFile || loading}
            className="btn-primary w-full"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Camera className="w-4 h-4" />
                Run ANPR
              </>
            )}
          </button>
          
          {result?.annotated_image_b64 && (
            <div>
              <h3 className="text-lg font-semibold text-white mb-3">Result</h3>
              <img 
                src={`data:image/jpeg;base64,${result.annotated_image_b64}`}
                alt="Detection result"
                className="w-full rounded-xl border border-slate-700"
              />
            </div>
          )}
        </div>
        
        <div className="space-y-6">
          {loading && (
            <div>
              <LoadingSpinner message="Processing Image" subMessage="Running ANPR pipeline..." />
              <div className="mt-4 space-y-2">
                {pipelineSteps.map((step, index) => (
                  <div key={index} className="flex items-center gap-3">
                    <div className={`w-2 h-2 rounded-full ${
                      index < 3 ? 'bg-blue-500' : 'bg-slate-600'
                    }`}></div>
                    <span className={`text-sm ${
                      index < 3 ? 'text-slate-200' : 'text-slate-500'
                    }`}>{step}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          {error && (
            <div className="card border-red-500/30 bg-red-500/10">
              <h3 className="text-red-400 font-semibold mb-2">Error</h3>
              <p className="text-slate-300">{error}</p>
            </div>
          )}
          
          {result && !loading && (
            <div>
              <h3 className="text-lg font-semibold text-white mb-4">
                Detected Plates ({result.valid_count}/{result.total_detected})
              </h3>
              {result.plates.length > 0 ? (
                <div className="space-y-4">
                  {result.plates.map((plate, index) => (
                    <PlateCard key={index} plate={plate} index={index} />
                  ))}
                </div>
              ) : (
                <p className="text-slate-400 text-center py-8">No plates detected</p>
              )}
            </div>
          )}
          
          {!selectedFile && !loading && (
            <div className="card text-center py-12">
              <Camera className="w-16 h-16 mx-auto mb-4 text-slate-600" />
              <p className="text-slate-400">Select an image to start detection</p>
            </div>
          )}
        </div>
      </div>
      
      {result && !loading && (
        <ProcessingSteps 
          annotatedB64={result.annotated_image_b64}
          plateResult={result.plates[0]}
        />
      )}
    </div>
  )
}
