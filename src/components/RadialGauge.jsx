import React from "react";

export default function RadialGauge({ value = 0 }) {
  const size = 56;
  const stroke = 6;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (Math.max(0, Math.min(100, value)) / 100) * circumference;
  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="block">
      <defs>
        <linearGradient id="g" x1="0" x2="1">
          <stop offset="0%" stopColor="#D4AF37" />
          <stop offset="100%" stopColor="#ffd88a" />
        </linearGradient>
      </defs>
      <circle cx={size/2} cy={size/2} r={radius} stroke="#0f1724" strokeWidth={stroke} fill="none" />
      <circle cx={size/2} cy={size/2} r={radius} stroke="url(#g)" strokeWidth={stroke} strokeLinecap="round" fill="none"
        strokeDasharray={circumference} strokeDashoffset={offset} transform={`rotate(-90 ${size/2} ${size/2})`} />
      <text x="50%" y="50%" dominantBaseline="middle" textAnchor="middle" fontSize="10" fill="#e6d9b2">{Math.round(value)}%</text>
      <title>Precedent Match</title>
    </svg>
  );
}