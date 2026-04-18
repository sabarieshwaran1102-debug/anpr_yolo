import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, X } from 'lucide-react'

export default function ImageDropzone({ onFileSelect, preview, onClear }) {
  const [isDragActive, setIsDragActive] = useState(false)
  
  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      onFileSelect(acceptedFiles[0])
    }
  }, [onFileSelect])
  
  const { getRootProps, getInputProps } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpg', '.jpeg', '.png', '.bmp', '.webp']
    },
    multiple: false,
    onDragEnter: () => setIsDragActive(true),
    onDragLeave: () => setIsDragActive(false)
  })
  
  if (preview) {
    return (
      <div className="relative">
        <img 
          src={preview} 
          alt="Preview" 
          className="w-full h-64 object-cover rounded-xl border-2 border-slate-700"
        />
        <button
          onClick={onClear}
          className="absolute top-2 right-2 bg-red-600 hover:bg-red-500 text-white p-2 rounded-lg transition-colors"
        >
          <X className="w-4 h-4" />
        </button>
      </div>
    )
  }
  
  return (
    <div
      {...getRootProps()}
      className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
        isDragActive 
          ? 'border-blue-500 bg-blue-500/10' 
          : 'border-slate-600 hover:border-slate-500 bg-slate-800/50'
      }`}
    >
      <input {...getInputProps()} />
      <Upload className="w-12 h-12 mx-auto mb-4 text-slate-400" />
      <p className="text-slate-300 font-medium mb-2">
        {isDragActive ? 'Drop the image here...' : 'Drag & drop an image here'}
      </p>
      <p className="text-slate-500 text-sm">
        or click to browse (JPG, PNG, BMP, WebP)
      </p>
    </div>
  )
}
