/**
 * ScrollChain Capital Grid Flow Visualization
 * Layer 45: Reputation-Backed Autonomous Capital Grid
 * 
 * This component visualizes capital flow between entities in the grid,
 * showing reputation-weighted transactions, NFT-gated access, and DAO governance.
 */

import React, { useState, useEffect } from 'react';
import * as d3 from 'd3';

interface EntityNode {
  id: string;
  name: string;
  reputation: number;
  nftTier: string;
  capital: number;
  x?: number;
  y?: number;
}

interface FlowLink {
  id: string;
  source: string;
  target: string;
  amount: number;
  type: string;
  status: string;
}

interface SimulationData {
  entities: {[key: string]: EntityNode};
  flows: FlowLink[];
  days: number;
  summary: {
    total_initial_capital: number;
    total_final_capital: number;
    total_yield_earned: number;
    growth_percentage: number;
    total_flows: number;
    completed_flows: number;
    rejected_flows: number;
  };
}

const CapitalFlowVisualization: React.FC = () => {
  const [simulationData, setSimulationData] = useState<SimulationData | null>(null);
  const [currentDay, setCurrentDay] = useState(1);
  const [isPlaying, setIsPlaying] = useState(false);
  const [simulationError, setSimulationError] = useState('');
  const [loading, setLoading] = useState(false);

  // Fetch simulation data
  const fetchSimulationData = async () => {
    setLoading(true);
    setSimulationError('');
    
    try {
      const response = await fetch('/api/grid/simulate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          days: 30,
          initial_capital: 10000
        })
      });
      
      if (!response.ok) {
        throw new Error(`Error: ${response.status} ${response.statusText}`);
      }
      
      const data = await response.json();
      
      if (data.error) {
        throw new Error(data.error);
      }
      
      setSimulationData(data.simulation);
      setCurrentDay(1);
    } catch (error) {
      setSimulationError(error.message || 'Failed to fetch simulation data');
    } finally {
      setLoading(false);
    }
  };

  // Initialize visualization
  useEffect(() => {
    if (!simulationData) return;
    
    // Set up D3 visualization
    const width = 800;
    const height = 600;
    const svg = d3.select('#flow-visualization')
      .append('svg')
      .attr('width', width)
      .attr('height', height);
    
    // Clear previous visualization
    svg.selectAll('*').remove();
    
    // Set up entities
    const entities = Object.values(simulationData.entities);
    
    // Create color scale based on reputation
    const colorScale = d3.scaleLinear<string>()
      .domain([0, 50, 100])
      .range(['#ff8c00', '#6a9ccc', '#2e7d32'])
      .interpolate(d3.interpolateRgb);
    
    // Set up force simulation
    const simulation = d3.forceSimulation<EntityNode>()
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(50));
    
    // Draw nodes
    const nodes = svg.selectAll('.node')
      .data(entities)
      .enter()
      .append('g')
      .attr('class', 'node')
      .attr('id', d => `node-${d.id}`);
    
    // Add node circles
    nodes.append('circle')
      .attr('r', d => 20 + (d.capital / 1000))
      .attr('fill', d => colorScale(d.reputation))
      .attr('stroke', '#333')
      .attr('stroke-width', 2);
    
    // Add node labels
    nodes.append('text')
      .attr('text-anchor', 'middle')
      .attr('dy', 4)
      .text(d => d.id)
      .attr('fill', '#fff')
      .attr('font-weight', 'bold')
      .attr('font-size', '10px');
    
    // Add capital labels
    nodes.append('text')
      .attr('text-anchor', 'middle')
      .attr('dy', 30)
      .text(d => `$${Math.round(d.capital)}`)
      .attr('fill', '#333')
      .attr('font-size', '9px');
    
    // Add NFT tier badges
    nodes.append('text')
      .attr('text-anchor', 'middle')
      .attr('dy', -20)
      .text(d => d.nftTier !== 'none' ? d.nftTier.toUpperCase() : '')
      .attr('fill', '#fff')
      .attr('font-size', '8px')
      .attr('font-weight', 'bold')
      .attr('background', '#333');
    
    // Set up links for the current day
    const currentDayFlows = simulationData.flows.filter(flow => 
      flow.day_created <= currentDay && 
      (flow.day_completed >= currentDay || flow.day_completed === null) &&
      flow.status !== 'rejected'
    );
    
    // Draw links
    const links = svg.selectAll('.link')
      .data(currentDayFlows)
      .enter()
      .append('path')
      .attr('class', 'link')
      .attr('id', d => `link-${d.id}`)
      .attr('stroke', d => {
        switch (d.flow_type) {
          case 'reputation_based': return '#2e7d32';
          case 'nft_backed': return '#6200ea';
          case 'dao_governed': return '#c62828';
          default: return '#666';
        }
      })
      .attr('stroke-width', d => 1 + (d.amount / 500))
      .attr('fill', 'none')
      .attr('marker-end', 'url(#arrow)');
    
    // Add arrow markers
    svg.append('defs').append('marker')
      .attr('id', 'arrow')
      .attr('viewBox', '0 -5 10 10')
      .attr('refX', 20)
      .attr('refY', 0)
      .attr('markerWidth', 6)
      .attr('markerHeight', 6)
      .attr('orient', 'auto')
      .append('path')
      .attr('d', 'M0,-5L10,0L0,5')
      .attr('fill', '#666');
    
    // Set up simulation tick
    simulation.nodes(entities).on('tick', () => {
      // Update node positions
      nodes
        .attr('transform', d => `translate(${d.x},${d.y})`);
      
      // Update link paths
      links.attr('d', d => {
        const source = simulationData.entities[d.source_id];
        const target = simulationData.entities[d.target_id];
        
        if (!source || !target || !source.x || !source.y || !target.x || !target.y) {
          return '';
        }
        
        const dx = target.x - source.x;
        const dy = target.y - source.y;
        const dr = Math.sqrt(dx * dx + dy * dy) * 2;
        
        return `M${source.x},${source.y}A${dr},${dr} 0 0,1 ${target.x},${target.y}`;
      });
    });
    
    // Add legend
    const legend = svg.append('g')
      .attr('class', 'legend')
      .attr('transform', 'translate(20, 20)');
    
    // Reputation legend
    legend.append('text')
      .attr('x', 0)
      .attr('y', 0)
      .text('Reputation:')
      .attr('font-weight', 'bold');
    
    const reputationLegendItems = [
      { label: 'High (80-100)', color: colorScale(90) },
      { label: 'Medium (40-79)', color: colorScale(60) },
      { label: 'Low (0-39)', color: colorScale(20) }
    ];
    
    reputationLegendItems.forEach((item, i) => {
      legend.append('rect')
        .attr('x', 0)
        .attr('y', 10 + (i * 20))
        .attr('width', 15)
        .attr('height', 15)
        .attr('fill', item.color);
      
      legend.append('text')
        .attr('x', 20)
        .attr('y', 22 + (i * 20))
        .text(item.label)
        .attr('font-size', '10px');
    });
    
    // Flow type legend
    legend.append('text')
      .attr('x', 0)
      .attr('y', 90)
      .text('Flow Types:')
      .attr('font-weight', 'bold');
    
    const flowLegendItems = [
      { label: 'Standard', color: '#666' },
      { label: 'Reputation-Based', color: '#2e7d32' },
      { label: 'NFT-Backed', color: '#6200ea' },
      { label: 'DAO-Governed', color: '#c62828' }
    ];
    
    flowLegendItems.forEach((item, i) => {
      legend.append('line')
        .attr('x1', 0)
        .attr('y1', 100 + (i * 20))
        .attr('x2', 15)
        .attr('y2', 100 + (i * 20))
        .attr('stroke', item.color)
        .attr('stroke-width', 2);
      
      legend.append('text')
        .attr('x', 20)
        .attr('y', 104 + (i * 20))
        .text(item.label)
        .attr('font-size', '10px');
    });
    
    return () => {
      // Cleanup
      svg.selectAll('*').remove();
      simulation.stop();
    };
  }, [simulationData, currentDay]);

  // Play/pause simulation
  useEffect(() => {
    if (!isPlaying || !simulationData) return;
    
    const intervalId = setInterval(() => {
      setCurrentDay(day => {
        if (day >= simulationData.days) {
          setIsPlaying(false);
          return simulationData.days;
        }
        return day + 1;
      });
    }, 1000);
    
    return () => clearInterval(intervalId);
  }, [isPlaying, simulationData]);

  // Day slider change handler
  const handleDayChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setCurrentDay(parseInt(e.target.value));
  };

  // Play/pause button handler
  const togglePlay = () => {
    setIsPlaying(!isPlaying);
  };

  // Calculate current state for summary stats
  const calculateCurrentStats = () => {
    if (!simulationData) return null;
    
    // Get daily state for current day (or last day if currentDay exceeds available data)
    const dayIndex = Math.min(currentDay - 1, simulationData.daily_state.length - 1);
    const dayState = simulationData.daily_state[dayIndex];
    
    // Calculate total capital at current day
    const totalCapital = Object.values(dayState.entities).reduce(
      (sum, entity) => sum + entity.current_capital, 
      0
    );
    
    // Get new and completed flows for the day
    const newFlows = dayState.new_flows.length;
    const completedFlows = dayState.completed_flows.length;
    
    return {
      day: dayState.day,
      totalCapital,
      newFlows,
      completedFlows
    };
  };

  const currentStats = calculateCurrentStats();

  return (
    <div className="scrollchain-capital-flow">
      <div className="card mb-4">
        <div className="card-header bg-dark text-white">
          <h5 className="mb-0">
            <i className="fas fa-project-diagram me-2"></i>
            Layer 45: Reputation-Backed Autonomous Capital Grid
          </h5>
        </div>
        <div className="card-body">
          {!simulationData && !loading && (
            <div className="text-center py-5">
              <h6 className="text-muted mb-4">No simulation data available</h6>
              <button 
                className="btn btn-primary btn-lg" 
                onClick={fetchSimulationData}
                disabled={loading}
              >
                {loading ? (
                  <>
                    <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                    Generating Simulation...
                  </>
                ) : (
                  <>
                    <i className="fas fa-play me-2"></i>
                    Run Capital Flow Simulation
                  </>
                )}
              </button>
              
              {simulationError && (
                <div className="alert alert-danger mt-3">
                  <i className="fas fa-exclamation-triangle me-2"></i>
                  {simulationError}
                </div>
              )}
            </div>
          )}
          
          {simulationData && (
            <div>
              <div className="row mb-3">
                <div className="col-md-8">
                  <div className="card">
                    <div className="card-header bg-light">
                      <div className="d-flex justify-content-between align-items-center">
                        <span>
                          <i className="fas fa-calendar-day me-2"></i>
                          Day: {currentDay} of {simulationData.days}
                        </span>
                        <div>
                          <button 
                            className="btn btn-sm btn-primary me-2" 
                            onClick={togglePlay}
                          >
                            {isPlaying ? (
                              <><i className="fas fa-pause"></i> Pause</>
                            ) : (
                              <><i className="fas fa-play"></i> Play</>
                            )}
                          </button>
                          <button 
                            className="btn btn-sm btn-secondary" 
                            onClick={() => setCurrentDay(1)}
                            disabled={currentDay === 1}
                          >
                            <i className="fas fa-redo"></i> Reset
                          </button>
                        </div>
                      </div>
                    </div>
                    <div className="card-body">
                      <input
                        type="range"
                        className="form-range"
                        min="1"
                        max={simulationData.days}
                        value={currentDay}
                        onChange={handleDayChange}
                      />
                      
                      <div id="flow-visualization" className="mt-3 border"></div>
                    </div>
                  </div>
                </div>
                
                <div className="col-md-4">
                  <div className="card h-100">
                    <div className="card-header bg-light">
                      <i className="fas fa-chart-line me-2"></i>
                      Simulation Statistics
                    </div>
                    <div className="card-body">
                      {currentStats && (
                        <div>
                          <h6 className="text-center text-primary mb-3">Day {currentStats.day} Status</h6>
                          
                          <div className="mb-4">
                            <div className="d-flex justify-content-between mb-1">
                              <span>Total Capital:</span>
                              <span className="fw-bold">${Math.round(currentStats.totalCapital).toLocaleString()}</span>
                            </div>
                            <div className="d-flex justify-content-between mb-1">
                              <span>New Flows Today:</span>
                              <span className="fw-bold">{currentStats.newFlows}</span>
                            </div>
                            <div className="d-flex justify-content-between">
                              <span>Completed Flows Today:</span>
                              <span className="fw-bold">{currentStats.completedFlows}</span>
                            </div>
                          </div>
                          
                          <h6 className="text-center text-success mb-3">Final Projection</h6>
                          
                          <div className="mb-3">
                            <div className="d-flex justify-content-between mb-1">
                              <span>Initial Capital:</span>
                              <span className="fw-bold">${Math.round(simulationData.summary.total_initial_capital).toLocaleString()}</span>
                            </div>
                            <div className="d-flex justify-content-between mb-1">
                              <span>Final Capital:</span>
                              <span className="fw-bold">${Math.round(simulationData.summary.total_final_capital).toLocaleString()}</span>
                            </div>
                            <div className="d-flex justify-content-between mb-1">
                              <span>Total Yield:</span>
                              <span className="fw-bold">${Math.round(simulationData.summary.total_yield_earned).toLocaleString()}</span>
                            </div>
                            <div className="d-flex justify-content-between mb-1">
                              <span>Growth:</span>
                              <span className="fw-bold text-success">+{simulationData.summary.growth_percentage.toFixed(2)}%</span>
                            </div>
                          </div>
                          
                          <h6 className="text-center text-info mb-3">Flow Summary</h6>
                          
                          <div>
                            <div className="d-flex justify-content-between mb-1">
                              <span>Total Flows:</span>
                              <span className="fw-bold">{simulationData.summary.total_flows}</span>
                            </div>
                            <div className="d-flex justify-content-between mb-1">
                              <span>Completed Flows:</span>
                              <span className="fw-bold text-success">{simulationData.summary.completed_flows}</span>
                            </div>
                            <div className="d-flex justify-content-between">
                              <span>Rejected Flows:</span>
                              <span className="fw-bold text-danger">{simulationData.summary.rejected_flows}</span>
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="row">
                <div className="col-12">
                  <div className="card">
                    <div className="card-header bg-light">
                      <i className="fas fa-medal me-2"></i>
                      Reputation NFTs
                    </div>
                    <div className="card-body">
                      <div className="row">
                        {['SolarVault Token', 'RoofingCred NFT', 'ScrollMint Pioneer', 'ReputationBond X'].map((nft, i) => (
                          <div key={i} className="col-md-3 mb-3">
                            <div className="card h-100 border-primary">
                              <div className="card-header bg-primary text-white">
                                <div className="d-flex justify-content-between align-items-center">
                                  <span>{nft}</span>
                                  <span><i className="fas fa-certificate"></i></span>
                                </div>
                              </div>
                              <div className="card-body">
                                <div className="text-center mb-3">
                                  <div className="bg-light p-3 rounded">
                                    <i className={`fas fa-${['sun', 'hard-hat', 'coins', 'award'][i]} fa-3x text-primary`}></i>
                                  </div>
                                </div>
                                <div className="small">
                                  <div className="d-flex justify-content-between mb-1">
                                    <span>Realm:</span>
                                    <span className="fw-bold">{['realm-solar', 'realm-construction', 'realm-mint', 'realm-core'][i]}</span>
                                  </div>
                                  <div className="d-flex justify-content-between mb-1">
                                    <span>CID:</span>
                                    <span className="fw-bold text-truncate" style={{maxWidth: '100px'}}>
                                      Qm{['Solar', 'Roof', 'Mint', 'RepX'][i]}123456789
                                    </span>
                                  </div>
                                  <div className="d-flex justify-content-between">
                                    <span>Type:</span>
                                    <span className="fw-bold">
                                      {['Vault Token', 'Reputation', 'Access', 'Bond'][i]}
                                    </span>
                                  </div>
                                </div>
                              </div>
                              <div className="card-footer bg-light">
                                <button className="btn btn-sm btn-outline-primary w-100">
                                  <i className="fas fa-info-circle me-1"></i>
                                  View Details
                                </button>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CapitalFlowVisualization;