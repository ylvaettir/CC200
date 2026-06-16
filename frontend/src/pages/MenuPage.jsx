import { useState, useEffect, useRef, useCallback } from 'react';
import { useParams } from 'react-router-dom';
import { motion, AnimatePresence, useInView } from 'framer-motion';
import { getCafeBySlug, getCafeCategories, createOrder } from '../api';
import Cart from '../components/Cart';

function CategorySection({ cat, idx, addToCart, setCategoryRef }) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: '-40px' });
  const catId = `cat-${cat.id}`;

  return (
    <motion.div
      ref={(el) => { ref.current = el; setCategoryRef(catId, el); }}
      data-catid={catId}
      initial={{ opacity: 0, y: 40 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.5, ease: [0.25, 0.46, 0.45, 0.94] }}
      className="mb-10"
    >
      <motion.div
        className="flex items-center gap-3 mb-5"
        initial={{ x: -20, opacity: 0 }}
        animate={inView ? { x: 0, opacity: 1 } : {}}
        transition={{ delay: 0.1, duration: 0.4 }}
      >
        <span className="w-1.5 h-7 bg-[#a78bfa] rounded-full" />
        <h2 className="text-xl font-bold text-[#2d1b4e] tracking-tight">{cat.name}</h2>
        <span className="ml-auto text-xs text-[#a78bfa] font-medium bg-[#a78bfa]/10 px-3 py-1 rounded-full">
          {cat.items.length} items
        </span>
      </motion.div>

      <div className="grid gap-3">
        <AnimatePresence>
          {cat.items.map((item, iidx) => (
            <MenuItemCard
              key={item.id}
              item={item}
              index={iidx}
              inView={inView}
              addToCart={addToCart}
            />
          ))}
        </AnimatePresence>
      </div>
    </motion.div>
  );
}

function MenuItemCard({ item, index, inView, addToCart }) {
  const [imgLoaded, setImgLoaded] = useState(false);

  return (
    <motion.div
      layout
      initial={{ opacity: 0, scale: 0.95, y: 20 }}
      animate={inView ? { opacity: 1, scale: 1, y: 0 } : {}}
      transition={{
        delay: index * 0.06,
        duration: 0.4,
        ease: [0.25, 0.46, 0.45, 0.94],
      }}
      whileHover={{ y: -3, boxShadow: '0 12px 40px rgba(0,0,0,0.08)' }}
      className="bg-white rounded-2xl p-4 border border-[#e0d6f0] flex items-center gap-4 cursor-pointer transition-shadow"
      onClick={() => addToCart(item)}
    >
      <div className="relative w-20 h-20 rounded-xl overflow-hidden flex-shrink-0 bg-[#f5f0fa]">
        {item.image && (
          <motion.img
            src={item.image}
            alt={item.name}
            initial={{ opacity: 0, scale: 1.1 }}
            animate={imgLoaded ? { opacity: 1, scale: 1 } : {}}
            onLoad={() => setImgLoaded(true)}
            className="w-full h-full object-cover"
          />
        )}
        {!imgLoaded && item.image && (
          <div className="absolute inset-0 bg-[#f5f0fa] animate-pulse" />
        )}
      </div>

      <div className="flex-1 min-w-0">
        <h3 className="font-semibold text-[#2d1b4e] text-base truncate">{item.name}</h3>
        {item.description && (
          <p className="text-sm text-[#7c6b9e] mt-0.5 line-clamp-1">{item.description}</p>
        )}
        <div className="flex items-center gap-2 mt-2">
          <span className="text-lg font-bold text-[#a78bfa]">${item.price}</span>
        </div>
      </div>

      <motion.button
        whileHover={{ scale: 1.1, backgroundColor: '#2d1b4e' }}
        whileTap={{ scale: 0.85 }}
        onClick={(e) => { e.stopPropagation(); addToCart(item); }}
        className="w-10 h-10 rounded-full bg-[#a78bfa] text-white flex items-center justify-center text-xl font-light flex-shrink-0 transition-colors"
      >
        <motion.span
          initial={{ rotate: 0 }}
          whileHover={{ rotate: 90 }}
          transition={{ duration: 0.2 }}
        >+</motion.span>
      </motion.button>
    </motion.div>
  );
}

export default function MenuPage() {
  const { slug, tableNumber } = useParams();
  const [cafe, setCafe] = useState(null);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [cart, setCart] = useState([]);
  const [showCart, setShowCart] = useState(false);
  const [orderResult, setOrderResult] = useState(null);
  const [customerName, setCustomerName] = useState('');
  const [notes, setNotes] = useState('');
  const [pageReady, setPageReady] = useState(false);
  const [activeTab, setActiveTab] = useState('all');
  const categoryRefs = useRef({});
  const tabsContainerRef = useRef(null);

  const tabs = [
    { id: 'all', label: 'All' },
    ...categories.map((c) => ({ id: `cat-${c.id}`, label: c.name })),
  ];

  const setCategoryRef = useCallback((catId, el) => {
    if (el) categoryRefs.current[catId] = el;
  }, []);

  const scrollToCategory = (tabId) => {
    setActiveTab(tabId);
    if (tabId === 'all') {
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }
    const el = categoryRefs.current[tabId];
    if (el) {
      const offset = 130;
      const top = el.getBoundingClientRect().top + window.scrollY - offset;
      window.scrollTo({ top, behavior: 'smooth' });
    }
  };

  useEffect(() => {
    if (categories.length === 0) return;
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length > 0) {
          const id = visible[0].target.dataset.catid;
          if (id) setActiveTab(id);
        }
      },
      { threshold: 0, rootMargin: '-130px 0px -50% 0px' }
    );
    Object.values(categoryRefs.current).forEach((el) => {
      if (el) observer.observe(el);
    });
    return () => observer.disconnect();
  }, [categories]);

  useEffect(() => {
    const load = async () => {
      try {
        const [cafeRes, catRes] = await Promise.all([
          getCafeBySlug(slug),
          getCafeCategories(slug),
        ]);
        setCafe(cafeRes.data);
        setCategories(catRes.data);
        setTimeout(() => setPageReady(true), 100);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [slug]);

  const addToCart = (item) => {
    setCart((prev) => {
      const existing = prev.find((i) => i.id === item.id);
      if (existing) {
        return prev.map((i) =>
          i.id === item.id ? { ...i, quantity: i.quantity + 1 } : i
        );
      }
      return [...prev, { ...item, quantity: 1 }];
    });
  };

  const updateQuantity = (itemId, delta) => {
    setCart((prev) =>
      prev
        .map((i) =>
          i.id === itemId ? { ...i, quantity: i.quantity + delta } : i
        )
        .filter((i) => i.quantity > 0)
    );
  };

  const totalItems = cart.reduce((s, i) => s + i.quantity, 0);
  const totalPrice = cart.reduce((s, i) => s + i.price * i.quantity, 0);

  const handleSubmitOrder = async () => {
    try {
      const res = await createOrder(slug, {
        table_id: null,
        customer_name: customerName,
        notes,
        items: cart.map((i) => ({
          menu_item_id: i.id,
          quantity: i.quantity,
        })),
      });
      setOrderResult(res.data);
      setCart([]);
      setShowCart(false);
    } catch (err) {
      alert('Failed to submit order. Please try again.');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#f5f0fa] flex flex-col items-center justify-center gap-4">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ repeat: Infinity, duration: 1.5, ease: 'linear' }}
          className="w-10 h-10 border-[3px] border-[#a78bfa] border-t-transparent rounded-full"
        />
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: [0, 1, 0] }}
          transition={{ repeat: Infinity, duration: 2 }}
          className="text-[#7c6b9e] text-sm"
        >
          Loading menu...
        </motion.p>
      </div>
    );
  }

  if (orderResult) {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="min-h-screen bg-[#f5f0fa] flex items-center justify-center p-4"
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.8, y: 30 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          transition={{ type: 'spring', stiffness: 150, damping: 15 }}
          className="bg-white rounded-3xl shadow-2xl p-10 max-w-sm w-full text-center relative overflow-hidden"
        >
          <motion.div
            initial={{ scale: 0, rotate: -180 }}
            animate={{ scale: 1, rotate: 0 }}
            transition={{ type: 'spring', stiffness: 200, damping: 12, delay: 0.2 }}
            className="w-20 h-20 bg-green-500 rounded-full flex items-center justify-center mx-auto mb-6"
          >
            <motion.svg
              initial={{ pathLength: 0 }}
              animate={{ pathLength: 1 }}
              transition={{ duration: 0.5, delay: 0.5 }}
              className="w-10 h-10 text-white"
              fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}
            >
              <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
            </motion.svg>
          </motion.div>

          <motion.h2
            initial={{ y: 10, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ delay: 0.4 }}
            className="text-2xl font-bold text-[#2d1b4e] mb-2"
          >
            Order Placed!
          </motion.h2>

          <motion.div
            initial={{ y: 10, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ delay: 0.5 }}
            className="text-[#7c6b9e] space-y-1"
          >
            <p>Order #<strong className="text-[#2d1b4e]">{orderResult.id}</strong></p>
            <p className="text-2xl font-bold text-[#a78bfa]">
              ${orderResult.total_price}
            </p>
          </motion.div>

          <motion.div
            initial={{ y: 10, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ delay: 0.6 }}
            className="mt-6 pt-6 border-t border-[#e0d6f0]"
          >
            <p className="text-sm text-[#7c6b9e]">
              Your order is being prepared. We'll bring it to your table shortly!
            </p>
          </motion.div>

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => setOrderResult(null)}
            className="mt-6 text-sm text-[#a78bfa] font-medium hover:underline"
          >
            Back to menu
          </motion.button>
        </motion.div>
      </motion.div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="min-h-screen bg-[#f5f0fa]"
    >
      {cafe && (
        <motion.div
          initial={{ y: -60, opacity: 0 }}
          animate={pageReady ? { y: 0, opacity: 1 } : {}}
          transition={{ type: 'spring', stiffness: 80, damping: 15 }}
          className="relative overflow-hidden bg-gradient-to-br from-[#2d1b4e] via-[#3d2b5e] to-[#1a0e28] text-white px-6 pt-12 pb-16 shadow-xl"
        >
          <motion.div
            animate={{ rotate: [0, 10, -10, 0], scale: [1, 1.1, 1.1, 1] }}
            transition={{ repeat: Infinity, duration: 20, ease: 'easeInOut' }}
            className="absolute -top-20 -right-20 w-64 h-64 bg-[#a78bfa]/10 rounded-full blur-3xl"
          />
          <motion.div
            animate={{ rotate: [0, -15, 15, 0], scale: [1, 1.2, 1.2, 1] }}
            transition={{ repeat: Infinity, duration: 25, ease: 'easeInOut' }}
            className="absolute -bottom-10 -left-10 w-48 h-48 bg-[#a78bfa]/5 rounded-full blur-3xl"
          />

          <div className="relative max-w-2xl mx-auto">
            <motion.div
              initial={{ x: -20, opacity: 0 }}
              animate={pageReady ? { x: 0, opacity: 1 } : {}}
              transition={{ delay: 0.1 }}
            >
              {tableNumber && (
                <motion.span
                  initial={{ opacity: 0, y: -10 }}
                  animate={pageReady ? { opacity: 1, y: 0 } : {}}
                  transition={{ delay: 0.2 }}
                  className="inline-block text-xs bg-white/10 backdrop-blur-sm px-3 py-1 rounded-full text-[#c4b5e3] mb-3"
                >
                  Table #{tableNumber}
                </motion.span>
              )}
              <h1 className="text-3xl font-bold tracking-tight">{cafe.name}</h1>
              {cafe.description && (
                <motion.p
                  initial={{ opacity: 0 }}
                  animate={pageReady ? { opacity: 1 } : {}}
                  transition={{ delay: 0.3, duration: 0.8 }}
                  className="text-[#c4b5e3] mt-2 text-sm leading-relaxed max-w-md"
                >
                  {cafe.description}
                </motion.p>
              )}
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={pageReady ? { opacity: 1, y: 0 } : {}}
              transition={{ delay: 0.4 }}
              className="mt-6 flex gap-2"
            >
              <div className="flex-1 h-2 bg-white/10 rounded-full overflow-hidden">
                <motion.div
                  initial={{ width: '0%' }}
                  animate={pageReady ? { width: '100%' } : {}}
                  transition={{ duration: 1.5, ease: 'easeInOut', delay: 0.5 }}
                  className="h-full bg-[#a78bfa] rounded-full"
                />
              </div>
            </motion.div>
          </div>
        </motion.div>
      )}

      <div className="max-w-2xl mx-auto px-4 -mt-6 relative z-10">
        <motion.div
          ref={tabsContainerRef}
          initial={{ y: 20, opacity: 0 }}
          animate={pageReady ? { y: 0, opacity: 1 } : {}}
          transition={{ delay: 0.3 }}
          className="bg-white rounded-2xl shadow-lg border border-[#e0d6f0] p-1.5 mb-8 flex gap-1 overflow-x-auto sticky top-4 z-20"
        >
          {tabs.map((tab) => (
            <motion.button
              key={tab.id}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => scrollToCategory(tab.id)}
              className={`flex-1 py-2.5 px-3 text-sm font-medium rounded-xl whitespace-nowrap transition-colors ${
                activeTab === tab.id
                  ? 'bg-[#2d1b4e] text-white shadow-sm'
                  : 'text-[#7c6b9e] hover:text-[#2d1b4e]'
              }`}
            >
              {tab.label}
            </motion.button>
          ))}
        </motion.div>

        <AnimatePresence>
          {categories.map((cat, idx) => (
            <CategorySection key={cat.id} cat={cat} idx={idx} addToCart={addToCart} setCategoryRef={setCategoryRef} />
          ))}
        </AnimatePresence>

        {categories.length === 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center py-20"
          >
            <p className="text-[#7c6b9e]">No menu items available yet.</p>
          </motion.div>
        )}

        <div className="h-32" />
      </div>

      <AnimatePresence>
        {cart.length > 0 && (
          <motion.div
            initial={{ y: 100, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: 100, opacity: 0 }}
            transition={{ type: 'spring', stiffness: 300, damping: 25 }}
            className="fixed bottom-0 left-0 right-0 z-50"
          >
            <motion.div
              layout
              className="bg-white/90 backdrop-blur-xl border-t border-[#e0d6f0] shadow-2xl"
            >
              <motion.button
                whileHover={{ backgroundColor: '#3d2b5e' }}
                onClick={() => setShowCart(!showCart)}
                className="w-full bg-[#2d1b4e] text-white px-6 py-4 flex justify-between items-center"
              >
                <motion.span
                  className="flex items-center gap-2"
                  whileHover={{ gap: '12px' }}
                >
                  <motion.span
                    animate={{ scale: [1, 1.2, 1] }}
                    transition={{ repeat: cart.length > 0 ? Infinity : 0, duration: 2 }}
                    className="w-6 h-6 bg-[#a78bfa] rounded-full flex items-center justify-center text-xs font-bold"
                  >
                    {totalItems}
                  </motion.span>
                  <span className="font-medium">View Order</span>
                </motion.span>
                <motion.span
                  key={totalPrice}
                  initial={{ scale: 1.3 }}
                  animate={{ scale: 1 }}
                  className="font-bold text-lg"
                >
                  ${totalPrice.toFixed(2)}
                </motion.span>
              </motion.button>

              <AnimatePresence>
                {showCart && (
                  <Cart
                    cart={cart}
                    updateQuantity={updateQuantity}
                    totalPrice={totalPrice}
                    customerName={customerName}
                    setCustomerName={setCustomerName}
                    notes={notes}
                    setNotes={setNotes}
                    onSubmit={handleSubmitOrder}
                  />
                )}
              </AnimatePresence>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
