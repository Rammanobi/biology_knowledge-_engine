import { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import * as d3 from 'd3';
import type { Paper } from '../services/api';

interface ConstellationMapProps {
  papers: Paper[];
}

export default function ConstellationMap({ papers }: ConstellationMapProps) {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!papers || papers.length === 0 || !svgRef.current) return;

    const width = 800;
    const height = 400;

    // Clear previous content
    d3.select(svgRef.current).selectAll('*').remove();

    const svg = d3.select(svgRef.current)
      .attr('width', width)
      .attr('height', height);

    // Create nodes from papers
    const nodes = papers.map((paper) => ({
      id: paper.pmcid,
      name: paper.title.substring(0, 30) + '...',
      organism: paper.organism || 'unknown',
      x: Math.random() * width,
      y: Math.random() * height,
    }));

    // Create links between similar organisms
    const links: any[] = [];
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        if (nodes[i].organism === nodes[j].organism && Math.random() > 0.7) {
          links.push({ source: nodes[i], target: nodes[j] });
        }
      }
    }

    // Force simulation
    const simulation = d3.forceSimulation(nodes as any)
      .force('link', d3.forceLink(links).distance(100))
      .force('charge', d3.forceManyBody().strength(-200))
      .force('center', d3.forceCenter(width / 2, height / 2));

    // Draw links
    const link = svg.append('g')
      .selectAll('line')
      .data(links)
      .enter().append('line')
      .attr('stroke', '#3b82f6')
      .attr('stroke-opacity', 0.3)
      .attr('stroke-width', 1);

    // Draw nodes
    const node = svg.append('g')
      .selectAll('circle')
      .data(nodes)
      .enter().append('circle')
      .attr('r', 8)
      .attr('fill', '#22d3ee')
      .attr('stroke', '#fff')
      .attr('stroke-width', 2)
      .style('cursor', 'pointer')
      .on('mouseover', function(_event, d: any) {
        d3.select(this).attr('r', 12);
        svg.append('text')
          .attr('id', 'tooltip')
          .attr('x', d.x + 15)
          .attr('y', d.y)
          .attr('fill', '#fff')
          .attr('font-size', '12px')
          .text(d.name);
      })
      .on('mouseout', function() {
        d3.select(this).attr('r', 8);
        svg.select('#tooltip').remove();
      });

    // Update positions
    simulation.on('tick', () => {
      link
        .attr('x1', (d: any) => d.source.x)
        .attr('y1', (d: any) => d.source.y)
        .attr('x2', (d: any) => d.target.x)
        .attr('y2', (d: any) => d.target.y);

      node
        .attr('cx', (d: any) => d.x)
        .attr('cy', (d: any) => d.y);
    });

  }, [papers]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.4 }}
      className="glass-card p-6"
    >
      <h2 className="text-xl font-semibold mb-4">Space Biology Constellation Map</h2>
      <div className="bg-space-dark rounded-xl p-4 overflow-hidden">
        <svg ref={svgRef} className="w-full"></svg>
      </div>
      <p className="text-sm text-gray-400 mt-4">
        Interactive network showing relationships between papers. Hover over nodes to see details.
      </p>
    </motion.div>
  );
}
