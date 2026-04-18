export default function PlateCard({ plate, index }) {
  const borderColor = plate.valid ? 'border-green-500' : 'border-red-500'
  const tagClass = plate.valid ? 'tag-valid' : 'tag-invalid'
  const tagText = plate.valid ? 'Valid' : 'Invalid'
  
  return (
    <div className={`card border-l-4 ${borderColor} relative`}>
      <div className="flex justify-between items-start gap-4">
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-3">
            <span className="plate-badge">{plate.plate || 'UNKNOWN'}</span>
            <span className={`tag ${tagClass}`}>{tagText}</span>
          </div>
          
          <div className="grid grid-cols-2 gap-2 mb-3">
            <div className="bg-slate-800 rounded-lg p-2">
              <p className="label mb-1">State</p>
              <p className="text-sm text-slate-200">{plate.state || 'Unknown'}</p>
            </div>
            <div className="bg-slate-800 rounded-lg p-2">
              <p className="label mb-1">District</p>
              <p className="text-sm text-slate-200">{plate.district || 'Unknown'}</p>
            </div>
          </div>
          
          {plate.raw_tokens && plate.raw_tokens.length > 0 && (
            <div className="mb-2">
              <p className="label mb-1">Raw OCR Tokens</p>
              <div className="flex flex-wrap gap-1">
                {plate.raw_tokens.map((token, i) => (
                  <span key={i} className="text-xs font-mono bg-slate-800 text-slate-400 px-2 py-1 rounded">
                    {token}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
        
        {plate.crop_image_b64 && (
          <div className="flex-shrink-0">
            <img 
              src={`data:image/jpeg;base64,${plate.crop_image_b64}`}
              alt="Plate crop"
              className="w-24 h-16 object-cover rounded-lg border border-slate-700"
            />
          </div>
        )}
      </div>
    </div>
  )
}
