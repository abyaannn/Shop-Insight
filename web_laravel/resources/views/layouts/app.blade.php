<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>@yield('title', 'Shop Insight') — Shop Insight</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Inter', sans-serif; }
        .bg-navy-deep { background-color: #081326; }
        @media print {
            .no-print {
                display: none !important;
            }
            body {
                background: white !important;
                color: #000 !important;
            }
            main {
                padding: 0 !important;
                overflow: visible !important;
            }
            .grid, div, .bg-white {
                break-inside: avoid;
            }
            * {
                -webkit-print-color-adjust: exact !important;
                print-color-adjust: exact !important;
            }
        }
    </style>
    @yield('styles')
</head>
<body class="bg-[#F8FAFC] text-gray-900 min-h-screen flex flex-col">

    <!-- Sticky Full-Width Top Header -->
    <header class="h-16 w-full sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-slate-200/80 flex items-center justify-between gap-4 px-6 shrink-0 shadow-xs">
        <div class="flex items-center space-x-4 min-w-0 whitespace-nowrap shrink-0">
            <button onclick="toggleSidebar()" class="p-2 rounded-lg text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500/20 shrink-0 no-print" title="Toggle Sidebar">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h12a2 2 0 012 2v12a2 2 0 01-2 2H6a2 2 0 01-2-2V6zm9 0v12"></path></svg>
            </button>
            <a href="{{ url('/') }}" onclick="closeSidebar()" class="flex items-center space-x-2 hover:opacity-90 transition shrink-0" title="Shop Insight">
                <img src="{{ asset('brand/svg/shop_insight_horizontal_light.svg') }}" alt="Shop Insight" class="h-7">
            </a>
            <div class="h-5 w-px bg-slate-200 shrink-0"></div>
            <h1 class="text-sm font-bold text-slate-800 truncate">@yield('page_title', 'Dashboard')</h1>
        </div>
        <div class="flex items-center space-x-3 shrink-0 whitespace-nowrap">
            <span class="px-2.5 py-1 rounded-full text-xs font-medium bg-blue-50 text-blue-700 border border-blue-200 whitespace-nowrap shrink-0">
                Data: Des 2023 – Nov 2025
            </span>
            <span class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200 whitespace-nowrap shrink-0">
                <span class="w-2 h-2 rounded-full bg-emerald-500 mr-1.5 animate-pulse"></span> Model Aktif
            </span>
            <button onclick="window.print()" class="no-print bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 text-xs font-medium px-2.5 py-1.5 rounded-lg flex items-center space-x-1.5 transition shadow-xs">
                <svg class="w-4 h-4 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z"></path></svg>
                <span>Cetak PDF</span>
            </button>
        </div>
    </header>

    <!-- Backdrop Overlay -->
    <div id="sidebar-backdrop" onclick="closeSidebar()" class="fixed inset-0 top-16 z-30 bg-slate-900/30 backdrop-blur-[1px] opacity-0 pointer-events-none transition-opacity duration-200 no-print"></div>

    <!-- Sidebar Drawer -->
    <aside id="sidebar" class="fixed top-16 left-0 bottom-0 z-40 w-72 bg-[#081326] flex flex-col transform -translate-x-full transition-transform duration-200 ease-out will-change-transform shadow-2xl no-print">
        <div class="w-72 flex flex-col h-full">
            
            <nav class="flex-1 px-4 pt-6 space-y-1 overflow-y-auto">
                <div class="text-[11px] font-semibold uppercase tracking-wider text-slate-400 px-3 mb-2">UTAMA</div>
                <a href="{{ route('overview') }}" onclick="closeSidebar()" class="whitespace-nowrap flex items-center justify-between px-4 py-3 rounded-lg text-sm {{ Route::is('overview') ? 'bg-blue-600 text-white font-medium shadow-sm' : 'text-slate-300 hover:bg-white/10 hover:text-white transition-colors' }}">
                    <span class="flex items-center min-w-0">
                        <svg class="w-5 h-5 mr-3 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"></path></svg>
                        <span>Ringkasan Eksekutif</span>
                    </span>
                </a>

                <div class="text-[11px] font-semibold uppercase tracking-wider text-slate-400 px-3 mt-5 mb-2">MODEL PREDIKTIF</div>
                <a href="{{ route('cancellation.index') }}" onclick="closeSidebar()" class="whitespace-nowrap flex items-center justify-between px-4 py-3 rounded-lg text-sm {{ Route::is('cancellation.*') ? 'bg-blue-600 text-white font-medium shadow-sm' : 'text-slate-300 hover:bg-white/10 hover:text-white transition-colors' }}">
                    <span class="flex items-center min-w-0">
                        <svg class="w-5 h-5 mr-3 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>
                        <span>Risiko Pembatalan</span>
                    </span>
                    <span class="text-[10px] font-mono px-1.5 py-0.5 rounded bg-white/10 text-slate-300 shrink-0 ml-2">RF</span>
                </a>
                <a href="{{ route('segmentation.index') }}" onclick="closeSidebar()" class="whitespace-nowrap flex items-center justify-between px-4 py-3 rounded-lg text-sm {{ Route::is('segmentation.*') ? 'bg-blue-600 text-white font-medium shadow-sm' : 'text-slate-300 hover:bg-white/10 hover:text-white transition-colors' }}">
                    <span class="flex items-center min-w-0">
                        <svg class="w-5 h-5 mr-3 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"></path></svg>
                        <span>Segmentasi Transaksi</span>
                    </span>
                    <span class="text-[10px] font-mono px-1.5 py-0.5 rounded bg-white/10 text-slate-300 shrink-0 ml-2">KM</span>
                </a>
                <a href="{{ route('forecast.index') }}" onclick="closeSidebar()" class="whitespace-nowrap flex items-center justify-between px-4 py-3 rounded-lg text-sm {{ Route::is('forecast.*') ? 'bg-blue-600 text-white font-medium shadow-sm' : 'text-slate-300 hover:bg-white/10 hover:text-white transition-colors' }}">
                    <span class="flex items-center min-w-0">
                        <svg class="w-5 h-5 mr-3 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path></svg>
                        <span>Prediksi Stok</span>
                    </span>
                    <span class="text-[10px] font-mono px-1.5 py-0.5 rounded bg-white/10 text-slate-300 shrink-0 ml-2">XGB</span>
                </a>

                <div class="text-[11px] font-semibold uppercase tracking-wider text-slate-400 px-3 mt-5 mb-2">SISTEM</div>
                <a href="{{ route('audit') }}" onclick="closeSidebar()" class="whitespace-nowrap flex items-center justify-between px-4 py-3 rounded-lg text-sm {{ Route::is('audit') ? 'bg-blue-600 text-white font-medium shadow-sm' : 'text-slate-300 hover:bg-white/10 hover:text-white transition-colors' }}">
                    <span class="flex items-center min-w-0">
                        <svg class="w-5 h-5 mr-3 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
                        <span>Audit & Arsitektur</span>
                    </span>
                </a>
            </nav>

            <div class="p-4 border-t border-slate-800">
                <div class="bg-slate-800/60 rounded-xl p-3 flex items-center space-x-3">
                    <div class="w-9 h-9 rounded-lg bg-blue-600 text-white font-bold flex items-center justify-center text-sm shrink-0 shadow-sm">SI</div>
                    <div class="min-w-0">
                        <p class="text-xs font-bold text-white truncate">Shop Insight Pro</p>
                        <p class="text-[10px] text-slate-400 truncate">Shopee Home & Living • v1.0</p>
                    </div>
                </div>
            </div>
        </div>
    </aside>

    <!-- Body Container (Main Content Area) -->
    <div class="flex flex-1 min-h-[calc(100vh-4rem)]">
        <!-- Main Content -->
        <main class="flex-1 w-full min-w-0 bg-slate-50/70 overflow-y-auto p-8">
            @yield('content')
        </main>
    </div>

    <script>
        function openSidebar() {
            const sidebar = document.getElementById('sidebar');
            const backdrop = document.getElementById('sidebar-backdrop');
            if (sidebar) sidebar.classList.remove('-translate-x-full');
            if (backdrop) {
                backdrop.classList.remove('opacity-0', 'pointer-events-none');
                backdrop.classList.add('opacity-100');
            }
        }

        function closeSidebar() {
            const sidebar = document.getElementById('sidebar');
            const backdrop = document.getElementById('sidebar-backdrop');
            if (sidebar) sidebar.classList.add('-translate-x-full');
            if (backdrop) {
                backdrop.classList.remove('opacity-100');
                backdrop.classList.add('opacity-0', 'pointer-events-none');
            }
        }

        function toggleSidebar() {
            const sidebar = document.getElementById('sidebar');
            if (sidebar && sidebar.classList.contains('-translate-x-full')) {
                openSidebar();
            } else {
                closeSidebar();
            }
        }

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                closeSidebar();
            }
        });
    </script>
    @yield('scripts')
</body>
</html>
