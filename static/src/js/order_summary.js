/** @odoo-module **/

import { Component, useState, onMounted } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";

class OrderSummaryModal extends Component {
    static template = "realtime_order_summary.OrderSummaryModal";

    setup() {
        this.bus = useService("bus_service");
        this.action = useService("action");
        console.log('this.props', this.props)
        this.orderId = this.props.action.params.order_id;
        this.deliveryIds = this.props.action.params.delivery_ids;
        this.productIds = this.props.action.params.product_ids;
        this.sale_id = '';

        this.state = useState({
            data: [],
            loading: true,
        });
        this.bus.subscribe("order_summary_channel", (payload) => {
            console.log('order_summary_channel', payload)
            this.loadData(payload.sale_id);
        });
        onMounted(() => {
            this.loadData(this.orderId);
            // this.bus.addEventListener("stock.move", this.onStockMove.bind(this));
        });
    }

    async loadData(sale_id) {
        console.log('sale_id', sale_id)
        this.state.loading = true;
        try {
            let token = localStorage.getItem("orderSummaryToken");
            console.log('token-------', token)
            if (!token) {
                console.error("Missing JWT token");
                const tokenResponse = await fetch("/api/v1/order-summary-token", {
                  method: "POST",
                  headers: { "Content-Type": "application/json" },
                });
                const tokenData = await tokenResponse.json();
                console.info("tokenResponse JWT token",tokenResponse, tokenData);

                localStorage.setItem("orderSummaryToken", tokenData.access_token);
            }

            const response = await fetch("/api/v1/order-summary", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`,
                },
                body: JSON.stringify({
                    jsonrpc: "2.0",
                    method: "call",
                    params: {
                        delivery_ids: this.deliveryIds,
                        product_templates: this.productIds,
                        sale_id: sale_id,
                    }
                })
            });
            const result = await response.json();

            console.log('result --', result.result)
            this.state.data = result.result;
            if (Array.isArray(result)) {
                console.error("Server returned error array:", result);
                this.state.data = [];  // send empty data to table
            } else if (result.error) {
                console.error("Server returned error:", result.error);
                this.state.data = [];  // send empty data to table
            } else if (!result || !result.result) {
                console.warn("No data returned, setting empty");
                this.state.data = [];
            } else {
                console.log("result --", result.result);
                this.state.data = result.result;
            }

        } catch (e) {
            console.error("order summary fetch error:", e);
        }
        this.state.loading = false;
    }

    onStockMove(event) {
        // any stock move updates
        this.loadData();
    }

    closeModal() {
        window.history.back();
    }

    get groupedData() {
        const result = {};
        for (const row of this.state.data) {
            if (!row || !row.delivery_name) {
                console.warn("Skipping invalid row", row);
                continue;
            }
            const key = row.delivery_name;
            if (!result[key]) {
                result[key] = {
                    delivery_state: row.delivery_state,
                    lines: [],
                };
            }
            result[key].lines.push(row);
        }
        return result;
    }

}

registry.category("actions").add("order_summary.modal", OrderSummaryModal);
