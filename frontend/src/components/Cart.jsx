import { motion, AnimatePresence } from 'framer-motion';

export default function Cart({
  cart,
  updateQuantity,
  totalPrice,
  customerName,
  setCustomerName,
  notes,
  setNotes,
  onSubmit,
}) {
  return (
    <motion.div
      initial={{ height: 0, opacity: 0 }}
      animate={{ height: 'auto', opacity: 1 }}
      exit={{ height: 0, opacity: 0 }}
      transition={{ duration: 0.3, ease: 'easeInOut' }}
      className="overflow-hidden"
    >
      <div className="max-h-72 overflow-y-auto px-6 py-4 space-y-3">
        <AnimatePresence initial={false}>
          {cart.map((item) => (
            <motion.div
              key={item.id}
              layout
              initial={{ opacity: 0, x: -20, height: 0 }}
              animate={{ opacity: 1, x: 0, height: 'auto' }}
              exit={{ opacity: 0, x: 20, height: 0 }}
              transition={{ duration: 0.25, ease: 'easeInOut' }}
              className="flex items-center justify-between py-2 border-b border-[#e0d6f0] last:border-0"
            >
              <div className="flex items-center gap-3 flex-1 min-w-0">
                <div className="w-10 h-10 rounded-lg bg-[#f5f0fa] overflow-hidden flex-shrink-0">
                  {item.image && (
                    <img src={item.image} alt={item.name} className="w-full h-full object-cover" />
                  )}
                </div>
                <div className="min-w-0">
                  <p className="font-medium text-[#2d1b4e] text-sm truncate">{item.name}</p>
                  <p className="text-xs text-[#7c6b9e]">${item.price} each</p>
                </div>
              </div>
              <div className="flex items-center gap-2 ml-3">
                <motion.button
                  whileTap={{ scale: 0.85 }}
                  onClick={() => updateQuantity(item.id, -1)}
                  className="w-7 h-7 rounded-full bg-[#f5f0fa] flex items-center justify-center text-[#7c6b9e] font-medium text-sm hover:bg-[#e0d6f0] transition-colors"
                >
                  −
                </motion.button>
                <motion.span
                  key={item.quantity}
                  initial={{ scale: 1.3 }}
                  animate={{ scale: 1 }}
                  className="w-6 text-center font-medium text-[#2d1b4e] text-sm"
                >
                  {item.quantity}
                </motion.span>
                <motion.button
                  whileTap={{ scale: 0.85 }}
                  onClick={() => updateQuantity(item.id, 1)}
                  className="w-7 h-7 rounded-full bg-[#a78bfa] flex items-center justify-center text-white font-medium text-sm hover:bg-[#9670d9] transition-colors"
                >
                  +
                </motion.button>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      <div className="px-6 pb-4 space-y-3">
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="space-y-2"
        >
          <input
            type="text"
            placeholder="Your name (optional)"
            value={customerName}
            onChange={(e) => setCustomerName(e.target.value)}
            className="w-full px-4 py-2.5 bg-[#f5f0fa] border border-[#e0d6f0] rounded-xl text-sm text-[#2d1b4e] placeholder-[#7c6b9e] focus:outline-none focus:ring-2 focus:ring-[#a78bfa]/30 focus:border-[#a78bfa] transition-all"
          />
          <textarea
            placeholder="Special notes (optional)"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            rows={2}
            className="w-full px-4 py-2.5 bg-[#f5f0fa] border border-[#e0d6f0] rounded-xl text-sm text-[#2d1b4e] placeholder-[#7c6b9e] focus:outline-none focus:ring-2 focus:ring-[#a78bfa]/30 focus:border-[#a78bfa] transition-all resize-none"
          />
        </motion.div>

        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="flex justify-between items-center pt-3 border-t border-[#e0d6f0]"
        >
          <span className="text-[#7c6b9e] text-sm">Total</span>
          <motion.span
            key={totalPrice}
            initial={{ scale: 1.3, color: '#a78bfa' }}
            animate={{ scale: 1, color: '#2d1b4e' }}
            className="font-bold text-xl text-[#2d1b4e]"
          >
            ${totalPrice.toFixed(2)}
          </motion.span>
        </motion.div>

        <motion.button
          whileHover={{ scale: 1.02, boxShadow: '0 8px 30px rgba(167,139,250,0.3)' }}
          whileTap={{ scale: 0.98 }}
          onClick={onSubmit}
          className="w-full bg-[#a78bfa] text-white py-3.5 rounded-xl font-semibold text-base shadow-lg hover:bg-[#9670d9] transition-colors relative overflow-hidden"
        >
          <motion.div
            className="absolute inset-0 bg-white/10"
            initial={{ x: '-100%' }}
            whileHover={{ x: '100%' }}
            transition={{ duration: 0.5 }}
          />
          Submit Order
        </motion.button>
      </div>
    </motion.div>
  );
}
