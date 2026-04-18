export default function ProcessingSteps({ annotatedB64, plateResult }) {
  return (
    <div className="mt-6">
      <h3 className="text-white font-semibold mb-4">Processing Steps</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
        {annotatedB64 && (
          <div>
            <p className="label mb-2">Annotated Result</p>
            <img 
              src={`data:image/jpeg;base64,${annotatedB64}`}
              alt="Annotated result"
              className="w-full h-48 object-cover rounded-lg border border-slate-700"
            />
          </div>
        )}
        {plateResult?.crop_image_b64 && (
          <div>
            <p className="label mb-2">Plate Crop</p>
            <img 
              src={`data:image/jpeg;base64,${plateResult.crop_image_b64}`}
              alt="Plate crop"
              className="w-full h-48 object-cover rounded-lg border border-slate-700"
            />
          </div>
        )}
      </div>
      
      <div className="bg-slate-800 rounded-lg p-4">
        <p className="text-xs text-slate-400 leading-relaxed">
          <strong>ANPR Pipeline:</strong> YOLOv8 detects plate regions → Crop with padding → 
          Resize 2x (CUBIC) → Grayscale → Bilateral filter (11,17,17) → Histogram equalization → 
          Adaptive threshold (MEAN_C) → Morphological cleaning → PaddleOCR on both gray & threshold images → 
          Smart character correction → Regex validation → RTO database lookup
        </p>
      </div>
    </div>
  )
}
