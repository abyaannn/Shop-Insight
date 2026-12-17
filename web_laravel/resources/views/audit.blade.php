@extends('layouts.app')

@section('title', 'Audit & Arsitektur')
@section('page_title', 'Audit & Arsitektur Sistem')

@section('content')
<div class="space-y-6">
    <!-- 4 Pilar Audit -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div class="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <div class="w-10 h-10 bg-green-50 rounded-lg flex items-center justify-center text-green-600 mb-4">
                <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
            </div>
            <h4 class="font-bold text-gray-800">Zero-PII Compliance</h4>
            <p class="text-sm text-gray-500 mt-2">Penyaringan otomatis 32 kolom bermuatan PII (nama, email, telepon) pada dataset Sept 2024.</p>
        </div>
        <div class="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <div class="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center text-blue-600 mb-4">
                <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"></path></svg>
            </div>
            <h4 class="font-bold text-gray-800">Date Recovery</h4>
            <p class="text-sm text-gray-500 mt-2">Pemulihan 1.980 pesanan tanpa tanggal melalui inferensi kolom <i>Waktu Pesanan Dibuat</i>.</p>
        </div>
        <div class="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <div class="w-10 h-10 bg-red-50 rounded-lg flex items-center justify-center text-red-600 mb-4">
                <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"></path></svg>
            </div>
            <h4 class="font-bold text-gray-800">Anti-Leakage Audit</h4>
            <p class="text-sm text-gray-500 mt-2">Pemisahan <i>Chronological Split</i> (80:20) tanpa pengacakan untuk mencegah kebocoran data masa depan.</p>
        </div>
        <div class="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
            <div class="w-10 h-10 bg-yellow-50 rounded-lg flex items-center justify-center text-yellow-600 mb-4">
                <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4"></path></svg>
            </div>
            <h4 class="font-bold text-gray-800">Log-Transformation</h4>
            <p class="text-sm text-gray-500 mt-2">Transformasi <code>log1p</code> pada fitur numerik untuk menormalisasi distribusi data yang skew.</p>
        </div>
    </div>

    <!-- Architecture & Model Specs -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <!-- Architecture Diagram -->
        <div class="bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
            <h3 class="text-lg font-bold text-gray-800 mb-6">Arsitektur Pipeline PHKM</h3>
            <div class="space-y-4">
                <div class="flex items-center">
                    <div class="w-32 py-2 bg-blue-600 text-white text-center text-xs font-bold rounded">RAW DATA</div>
                    <div class="flex-1 h-px bg-gray-200 mx-4"></div>
                    <div class="text-xs text-gray-500">CSV (Dataset_PHKM)</div>
                </div>
                <div class="flex items-center">
                    <div class="w-32 py-2 bg-green-600 text-white text-center text-xs font-bold rounded">PYTHON ENGINE</div>
                    <div class="flex-1 h-px bg-gray-200 mx-4"></div>
                    <div class="text-xs text-gray-500">Scikit-Learn, XGBoost, Pandas</div>
                </div>
                <div class="flex items-center">
                    <div class="w-32 py-2 bg-yellow-500 text-white text-center text-xs font-bold rounded">CONTRACT</div>
                    <div class="flex-1 h-px bg-gray-200 mx-4"></div>
                    <div class="text-xs text-gray-500">dashboard_data.json</div>
                </div>
                <div class="flex items-center">
                    <div class="w-32 py-2 bg-red-600 text-white text-center text-xs font-bold rounded">LARAVEL MVC</div>
                    <div class="flex-1 h-px bg-gray-200 mx-4"></div>
                    <div class="text-xs text-gray-500">Service Layer, SQLite History</div>
                </div>
                <div class="flex items-center">
                    <div class="w-32 py-2 bg-navy-deep text-white text-center text-xs font-bold rounded">UI DASHBOARD</div>
                    <div class="flex-1 h-px bg-gray-200 mx-4"></div>
                    <div class="text-xs text-gray-500">Blade, Tailwind, Chart.js</div>
                </div>
            </div>
        </div>

        <!-- Model Specifications -->
        <div class="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <div class="p-6 border-b border-gray-100">
                <h3 class="text-lg font-bold text-gray-800">Spesifikasi Model Terpadu</h3>
            </div>
            <div class="overflow-x-auto">
                <table class="w-full text-left text-sm">
                    <thead>
                        <tr class="bg-gray-50 text-xs font-bold text-gray-500 uppercase">
                            <th class="px-6 py-4">Modul</th>
                            <th class="px-6 py-4">Algoritma</th>
                            <th class="px-6 py-4">Metrik Utama</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-100">
                        <tr>
                            <td class="px-6 py-4 font-bold">Modul 1 (Agung)</td>
                            <td class="px-6 py-4">Random Forest (Tuned)</td>
                            <td class="px-6 py-4">AUC: {{ $rf['metrics_benchmark']['roc_auc'] ?? '0.7497' }}</td>
                        </tr>
                        <tr>
                            <td class="px-6 py-4 font-bold">Modul 2 (Hisam)</td>
                            <td class="px-6 py-4">K-Means Clustering</td>
                            <td class="px-6 py-4">Sil: {{ $km['silhouette_k4'] ?? '0.4447' }}</td>
                        </tr>
                        <tr>
                            <td class="px-6 py-4 font-bold text-blue-600">Modul 3 (Abyan)</td>
                            <td class="px-6 py-4 font-bold text-blue-600">XGBoost Regressor</td>
                            <td class="px-6 py-4 font-bold text-blue-600">R²: {{ $fc['metrics']['r2'] ?? '0.6471' }}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            <div class="p-6 bg-gray-50 border-t border-gray-100">
                <p class="text-xs text-gray-400 leading-relaxed">
                    * Metrik di atas disinkronkan secara otomatis dari <code>dashboard_data.json</code> hasil eksekusi pipeline Python terakhir.
                </p>
            </div>
        </div>
    </div>
</div>
@endsection
