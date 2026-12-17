<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class SimulationLog extends Model
{
    protected $fillable = [
        'module',
        'title',
        'inputs',
        'result',
        'notes',
    ];

    protected $casts = [
        'inputs' => 'array',
        'result' => 'array',
    ];
}
