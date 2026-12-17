<?php

namespace App\Http\Controllers;

use App\Models\SimulationLog;
use Illuminate\Http\Request;

class SimulationLogController extends Controller
{
    public function store(Request $request)
    {
        $validated = $request->validate([
            'module' => 'required|string',
            'title' => 'required|string',
            'inputs' => 'required|array',
            'result' => 'required|array',
            'notes' => 'nullable|string',
        ]);

        $log = SimulationLog::create($validated);

        return response()->json($log, 201);
    }

    public function destroy(SimulationLog $simulationLog)
    {
        $simulationLog->delete();
        return back()->with('success', 'Simulation log deleted.');
    }
}
