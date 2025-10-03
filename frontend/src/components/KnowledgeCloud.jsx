import { useEffect, useRef, useState } from 'react';
import * as d3 from 'd3';
import { getStateColor } from '../utils/colors';
import { formatDeweyCode } from '../utils/formatters';
import { getHousekeepingLabels } from '../services/api';

function KnowledgeCloud({ data, filters, timelinePosition, onNodeSelect, selectedNode }) {
  const svgRef = useRef(null);
  const containerRef = useRef(null);
  const [dimensions, setDimensions] = useState({ width: 800, height: 600 });
  const simulationRef = useRef(null);
  const [deweyLabels, setDeweyLabels] = useState({});

  // Load Dewey labels on mount
  useEffect(() => {
    const loadLabels = async () => {
      try {
        const data = await getHousekeepingLabels();
        setDeweyLabels(data.labels || {});
      } catch (error) {
        console.error('Failed to load Dewey labels:', error);
      }
    };
    loadLabels();
  }, []);

  // Handle container resize
  useEffect(() => {
    if (!containerRef.current) return;

    const resizeObserver = new ResizeObserver(entries => {
      for (let entry of entries) {
        const { width, height } = entry.contentRect;
        setDimensions({ width, height });
      }
    });

    resizeObserver.observe(containerRef.current);
    return () => resizeObserver.disconnect();
  }, []);

  // Filter data based on filters
  const getFilteredData = () => {
    if (!data || !data.nodes || !Array.isArray(data.nodes)) {
      return { nodes: [], links: [] };
    }

    let filteredNodes = [...data.nodes];

    // Apply state filter
    if (filters.states && filters.states.length > 0) {
      filteredNodes = filteredNodes.filter(node =>
        node && filters.states.includes(node.knowledge_state)
      );
    }

    // Apply Dewey code filter
    if (filters.deweyCode) {
      filteredNodes = filteredNodes.filter(node =>
        node && node.dewey_code && node.dewey_code.startsWith(filters.deweyCode)
      );
    }

    // Filter links to only include nodes that are in filtered nodes
    const nodeIds = new Set(filteredNodes.map(n => n.dewey_code));
    const filteredLinks = (data.links || []).filter(link =>
      link && nodeIds.has(link.source) && nodeIds.has(link.target)
    );

    return { nodes: filteredNodes, links: filteredLinks };
  };

  // Main D3 visualization effect
  useEffect(() => {
    if (!data || !svgRef.current) return;

    const { width, height } = dimensions;
    const filteredData = getFilteredData();

    // Clear previous content
    d3.select(svgRef.current).selectAll('*').remove();

    // Create SVG
    const svg = d3.select(svgRef.current)
      .attr('width', width)
      .attr('height', height);

    // Create zoom behavior
    const zoom = d3.zoom()
      .scaleExtent([0.1, 4])
      .on('zoom', (event) => {
        g.attr('transform', event.transform);
      });

    svg.call(zoom);

    // Create main group for zoom/pan
    const g = svg.append('g');

    // Create force simulation
    const simulation = d3.forceSimulation(filteredData.nodes)
      .force('link', d3.forceLink(filteredData.links)
        .id(d => d.dewey_code)
        .distance(100))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(d => getNodeRadius(d) + 5));

    simulationRef.current = simulation;

    // Create links
    const link = g.append('g')
      .selectAll('line')
      .data(filteredData.links)
      .join('line')
      .attr('stroke', '#999')
      .attr('stroke-opacity', 0.3)
      .attr('stroke-width', 1);

    // Create nodes
    const node = g.append('g')
      .selectAll('circle')
      .data(filteredData.nodes)
      .join('circle')
      .attr('r', d => getNodeRadius(d))
      .attr('fill', d => getStateColor(d.knowledge_state))
      .attr('stroke', d => selectedNode?.dewey_code === d.dewey_code ? '#000' : '#fff')
      .attr('stroke-width', d => selectedNode?.dewey_code === d.dewey_code ? 3 : 2)
      .style('cursor', 'pointer')
      .call(drag(simulation));

    // Add node labels
    const label = g.append('g')
      .selectAll('text')
      .data(filteredData.nodes)
      .join('text')
      .text(d => d.dewey_code)
      .attr('font-size', 10)
      .attr('dx', 12)
      .attr('dy', 4)
      .style('pointer-events', 'none')
      .style('user-select', 'none');

    // Add tooltips
    const tooltip = d3.select('body')
      .append('div')
      .attr('class', 'tooltip')
      .style('position', 'absolute')
      .style('visibility', 'hidden')
      .style('background-color', 'rgba(0, 0, 0, 0.8)')
      .style('color', 'white')
      .style('padding', '8px')
      .style('border-radius', '4px')
      .style('font-size', '12px')
      .style('pointer-events', 'none')
      .style('z-index', '1000');

    // Node interactions
    node
      .on('click', (event, d) => {
        event.stopPropagation();
        onNodeSelect(d);
      })
      .on('mouseover', (event, d) => {
        // Get label from housekeeping or fall back to code
        const label = deweyLabels[d.dewey_code] || d.dewey_code;
        
        tooltip
          .style('visibility', 'visible')
          .html(`
            <strong>${label}</strong><br/>
            Code: ${d.dewey_code}<br/>
            State: ${d.knowledge_state}<br/>
            Claims: ${d.total_claims}<br/>
            True: ${d.true_claims} | False: ${d.false_claims}<br/>
            Unknown: ${d.unknown_facts}
          `);
      })
      .on('mousemove', (event) => {
        tooltip
          .style('top', (event.pageY - 10) + 'px')
          .style('left', (event.pageX + 10) + 'px');
      })
      .on('mouseout', () => {
        tooltip.style('visibility', 'hidden');
      });

    // Update positions on simulation tick
    simulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node
        .attr('cx', d => d.x)
        .attr('cy', d => d.y);

      label
        .attr('x', d => d.x)
        .attr('y', d => d.y);
    });

    // Cleanup
    return () => {
      simulation.stop();
      tooltip.remove();
    };
  }, [data, dimensions, filters, selectedNode, timelinePosition, deweyLabels]);

  // Helper function to calculate node radius
  const getNodeRadius = (node) => {
    const baseRadius = 5;
    const scale = 2;
    return baseRadius + Math.sqrt(node.total_claims || 0) * scale;
  };

  // Drag behavior
  const drag = (simulation) => {
    function dragstarted(event) {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      event.subject.fx = event.subject.x;
      event.subject.fy = event.subject.y;
    }

    function dragged(event) {
      event.subject.fx = event.x;
      event.subject.fy = event.y;
    }

    function dragended(event) {
      if (!event.active) simulation.alphaTarget(0);
      event.subject.fx = null;
      event.subject.fy = null;
    }

    return d3.drag()
      .on('start', dragstarted)
      .on('drag', dragged)
      .on('end', dragended);
  };

  return (
    <div ref={containerRef} className="knowledge-cloud">
      <svg ref={svgRef}></svg>
      {(!data || !data.nodes || data.nodes.length === 0) && (
        <div className="no-data">
          <p>No data available</p>
        </div>
      )}
    </div>
  );
}

export default KnowledgeCloud;